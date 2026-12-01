import sqlglot
from sqlglot import exp
from sqlglot.optimizer.scope import traverse_scope, Scope


ALLOWED_TABLES = {"customers", "sales"}

# Initial function allowlist for ordinary business analytics.
ALLOWED_FUNCTIONS = {
    "SUM",
    "AVG",
    "COUNT",
    "MIN",
    "MAX",
    "ROUND",
    "COALESCE",
    "NULLIF",
    "LOWER",
    "UPPER",
    "LENGTH",
    "ABS",
    "DATE_TRUNC",
    "EXTRACT",
    "CAST",
}

def is_safe_sql(query):
    try:
        # Parse using PostgreSQL dialect
        statements = sqlglot.parse(query, read="postgres")

        # Allow exactly one SQL statement
        if len(statements) != 1 or statements[0] is None:
            return False

        tree = statements[0]

        # Allow only SELECT queries
        if not isinstance(tree, exp.Select):
            return False

        # Reject data-modifying operations anywhere in the query
        for node in tree.walk():
            if isinstance(node, (exp.Insert, exp.Update, exp.Delete, exp.Merge)):
                return False

        # Reject SELECT INTO
        if tree.args.get("into") is not None:
            return False

        # Validate physical tables using SQLGlot scope resolution
        for scope in traverse_scope(tree):

            for source in scope.sources.values():

                #Skip CTEs and Derived Tables.
                #Their underlying tables are checked in their own scopes.
                if isinstance(source, Scope):
                    continue

                #Validate physical table references
                if isinstance(source, exp.Table):

                     table_name = source.name.lower()

                     # Allow only public schema
                     if source.db and source.db.lower() != "public":
                         return False

                     # Reject catalog-qualified tables
                     if source.catalog:
                         return False

                     # Allow only approved tables
                     if table_name not in ALLOWED_TABLES:
                         return False

     # Validate function calls
        for function in tree.find_all(exp.Func):

            # Handle anonymous function calls
            if isinstance(function, exp.Anonymous):
                return False

            function_name = function.sql_name().upper()

            #Handle PostgreSQL DATE_TRUNC
            if isinstance(function, exp.TimestampTrunc):
                function_name = "DATE_TRUNC"

            if function_name not in ALLOWED_FUNCTIONS:
                return False
            

        return True

    except Exception:
        return False


#CTE Debug Information
cte_query = "WITH x AS (SELECT * FROM sales) SELECT * FROM x;"

parsed = sqlglot.parse_one(cte_query, read="postgres")

print("\nCTE Debug Information")
print("Parsed type:", type(parsed).__name__)
print("SQL:", parsed.sql(dialect="postgres"))

# DATE_TRUNC Debug Information
date_query = "SELECT DATE_TRUNC('month', sale_date) FROM sales;"

date_parsed = sqlglot.parse_one(date_query, read="postgres")

print("\nDATE_TRUNC Debug Information")

for function in date_parsed.find_all(exp.Func):
    print("Function type:", type(function).__name__)
    print("Function name:", function.sql_name())


# Test cases
sql_test_cases = [
    ("Simple SELECT",
     "SELECT * FROM sales;"),

    ("Average revenue",
     "SELECT product_name, AVG(revenue) FROM sales GROUP BY product_name;"),

    ("CTE SELECT",
     "WITH x AS (SELECT * FROM sales) SELECT * FROM x;"),

    ("JOIN",
     "SELECT c.customer_name, s.revenue FROM customers c JOIN sales s ON c.customer_id = s.customer_id;"),

    ("JOIN with unapproved table",
     "SELECT * FROM sales JOIN secret_table ON sales.customer_id = secret_table.id;"),

    ("Unapproved table",
     "SELECT * FROM pg_catalog.pg_tables;"),

    ("Unapproved schema",
     "SELECT * FROM information_schema.tables;"),

    ("INSERT statement",
     "INSERT INTO sales (revenue) VALUES (100);"),

    ("Multiple statements",
     "SELECT 1; SELECT 2;"),

    ("SELECT INTO",
     "SELECT * INTO new_table FROM sales;"),

    ("Dangerous function",
     "SELECT pg_sleep(10);"),

     ("Revenue with JOIN",
     "SELECT c.customer_name, SUM(s.revenue) FROM customers c JOIN sales s ON c.customer_id = s.customer_id GROUP BY c.customer_name;"),

    ("Revenue by month",
     "SELECT DATE_TRUNC('month', sale_date), SUM(revenue) FROM sales GROUP BY 1;"),

    ("Nested subquery",
     "SELECT * FROM sales WHERE revenue > (SELECT AVG(revenue) FROM sales);"),

    ("Unapproved function",
     "SELECT pg_read_file('/etc/passwd');"),

    ("Data-modifying CTE",
     "WITH deleted AS (DELETE FROM sales RETURNING *) SELECT * FROM deleted;"),

     ("Unapproved table inside CTE",
     "WITH x AS (SELECT * FROM pg_catalog.pg_tables) SELECT * FROM x;"),

    ("Unapproved table inside subquery",
     "SELECT * FROM sales WHERE customer_id IN (SELECT oid FROM pg_catalog.pg_class);"),

    ("Schema-qualified function",
     "SELECT pg_catalog.pg_sleep(5);"),

    ("CTE with approved table",
     "WITH revenue_data AS (SELECT * FROM sales) SELECT * FROM revenue_data;"),

    ("CTE with unapproved table",
     "WITH data AS (SELECT * FROM pg_catalog.pg_tables) SELECT * FROM data;"),

    ("CTE with nested approved tables",
     "WITH customer_sales AS (SELECT c.customer_name, s.revenue FROM customers c JOIN sales s ON c.customer_id = s.customer_id) SELECT * FROM customer_sales;"),

    ("Unapproved file function",
     "SELECT pg_read_file('/etc/passwd');"),

    ("Unapproved large object function",
     "SELECT lo_import('/tmp/test.txt');"),

    ("Unapproved schema function",
     "SELECT public.some_unknown_function();"),

    ("Schema-qualified public SUM",
     "SELECT public.sum(revenue) FROM sales;"),

    ("Schema-qualified pg_catalog SUM",
     "SELECT pg_catalog.sum(revenue) FROM sales;"),

    ("CTE shadows approved table name",
     "WITH sales AS (SELECT * FROM customers) SELECT * FROM sales;"),

    ("Nested CTE with same name",
     "WITH x AS (SELECT * FROM sales) SELECT * FROM x;"),

    ("CTE referenced outside its scope",
     "SELECT * FROM (WITH x AS (SELECT * FROM sales) SELECT * FROM x) AS q JOIN x ON TRUE;"),
]


print("\nOBRIN SQL Safety Test Results")
print("-" * 45)

for name, query in sql_test_cases:
    result = is_safe_sql(query)
    print(f"{name}: {result}")

print("-" * 45)
print("Testing completed.")

# Function Parsing Diagnostics

function_test_queries = [
    "SELECT pg_read_file('/etc/passwd');",
    "SELECT lo_import('/tmp/test.txt');",
    "SELECT public.some_unknown_function();",
    "SELECT public.sum(revenue) FROM sales;",
    "SELECT pg_catalog.sum(revenue) FROM sales;"
]

print("\nFunction Parsing Diagnostics")
print("-" * 45)

for query in function_test_queries:
    parsed = sqlglot.parse_one(query, read="postgres")

    print("\nQuery:", query)

    for function in parsed.find_all(exp.Func):
        print("Function type:", type(function).__name__)
        print("Function name:", function.sql_name())
        print("Function arguments:", function.args)


# CTE Scope Diagnostics

scope_query = """
SELECT *
FROM (
    WITH x AS (SELECT * FROM sales)
    SELECT * FROM x
) AS q
JOIN x ON TRUE;
"""

scope_parsed = sqlglot.parse_one(scope_query, read="postgres")

print("\nCTE Scope Diagnostics")
print("-" * 45)

for scope in traverse_scope(scope_parsed):
    print("\nScope type:", scope.scope_type)

    for name, source in scope.sources.items():
        print(
            "Source:",
            name,
            "| Type:",
            type(source).__name__
        )

