from core.sql_validator import is_safe_sql

tests = [
    (
        "Approved table",
        "SELECT * FROM sales"
    ),
    (
        "Approved table with unapproved table",
        "SELECT * FROM sales JOIN secret_table ON sales.customer_id = secret_table.id"
    ),
    (
        "Approved table with unapproved table in subquery",
        "SELECT * FROM sales WHERE customer_id IN (SELECT id FROM secret_table)"
    ),
]

print("\n--- VALIDATOR LOOPHOLE INVESTIGATION ---\n")

for name, query in tests:
    result = is_safe_sql(query)
    print(f"{name}: {result}")