def build_schema_text(schema):

    schema_text= ""
    current_table = None

    for table, column in schema:

        if table != current_table:
            schema_text += f"\n{table}:\n"
            current_table = table

        schema_text += f"  - {column}\n"

    return schema_text
