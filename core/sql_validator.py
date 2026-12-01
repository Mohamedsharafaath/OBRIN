import sqlglot
from sqlglot import exp
from sqlglot.optimizer.scope import traverse_scope, Scope

ALLOWED_TABLES = {
    "customers",
    "sales"
}

ALLOWED_FUNCTIONS ={
     "SUM", "AVG", "COUNT", "MIN", "MAX",
    "ROUND", "COALESCE", "NULLIF", "LOWER",
    "UPPER", "LENGTH", "ABS", "DATE_TRUNC",
    "EXTRACT", "CAST","LAG","CASE"
}

def is_safe_sql(query):
    try:
        statements = sqlglot.parse(query, read="postgres")

        if len(statements) !=1 or statements[0] is None:
            return False

        tree = statements[0]

        if not isinstance(tree, exp.Select):
            return False

        for node in tree.walk():

            if isinstance(node, (exp.Insert, exp.Update, exp.Delete, exp.Merge)):
                return False

            if isinstance(node, exp.Select) and node.args.get("into") is not None:
                return False

        for scope in traverse_scope(tree):

            for source in scope.sources.values():

                if isinstance(source, Scope):
                    continue

                if isinstance(source, exp.Table):

                    table_name = source.name.lower()

                    if source.db and source.db.lower() != "public":
                        return False

                    if source.catalog:
                        return False

                    if table_name not in ALLOWED_TABLES:
                        return False

        #Validate all functions in the query.
        for function in tree.find_all(exp.Func):

            if isinstance(function, (exp.If, exp.And, exp.Or, exp.Not)):
                continue

            print("Detected function:", function.sql_name())
            print("Function type:", type(function).__name__)

            if isinstance(function, exp.Anonymous):
                return False

            function_name = function.sql_name().upper()

            if isinstance(function, exp.TimestampTrunc):
                function_name = "DATE_TRUNC"

            if function_name not in ALLOWED_FUNCTIONS:
                return False

        return True

    except Exception:
        return False


    