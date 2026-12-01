from sqlglot import parse
from sqlglot.optimizer.scope import traverse_scope

query = """
SELECT *
FROM sales
JOIN secret_table
    ON sales.customer_id = secret_table.id;
"""

tree = parse(query, read="postgres")[0]

print("--- SQLGlot Scope Diagnostics ---")

for scope_number, scope in enumerate(traverse_scope(tree), start=1):

    print(f"\nScope {scope_number}")

    for source_name, source in scope.sources.items():

        print(
            "Source:",
            source_name,
            "| Type:",
            type(source).__name__
        )