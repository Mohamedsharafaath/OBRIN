import psycopg
from dotenv import load_dotenv
from core.sql_validator import is_safe_sql
from db.connection import (create_connection, get_database_schema, get_business_metrics)
from core.ai_engine import call_openai, generate_business_insights

load_dotenv()

connection = create_connection()

print(
    "Connected database user:",
    connection.execute("SELECT current_user").fetchone()[0]

)

cursor = connection.cursor()

cursor.execute("SHOW statement_timeout")
print("Database query timeout:", cursor.fetchone()[0])

conversation_history=[]

schema = get_database_schema(cursor)

schema_text = ""

current_table = None
for table , column in schema:
    if table !=current_table:
        schema_text += f"\n{table}:\n"
        current_table = table

    schema_text += f"  - {column}\n"


print("Database Schema:")
print(schema_text)


while True:
    question = input("Ask OBRIN: ").strip()

    if question.lower() == "exit":
        break

    if question.lower() == "analyze my business":

        metrics = get_business_metrics(cursor)

        insights = generate_business_insights(metrics)

        if insights is None:
            continue

        print("\nOBRIN Business Analysis:")
        print(insights)

        continue

        

    response = call_openai(
        f"""
        You are OBRIN, an AI business Analyst.

        Your job is to convert the user's business question into a PostgreSQL SQL query.


        DATABASE SCHEMA:
        {schema_text}

        SQL GENERATION RULES:

        1. Use only tables and columns that exist in the database schema.
        2. Use valid PostgreSQL syntax.
        3. For totals, use SUM().
        4. For counts, use COUNT().
        5. For averages, use AVG().
        6. For minimum or maximum values, use MIN() or MAX().
        7. Use GROUP BY when comparing values across categories.
        8. Use ORDER BY and LIMIT when the user asks for top or bottom results.
        9. Use JOIN when information from multiple tables is required.
        10. Never use INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE, CREATE, GRANT or REVOKE.
        11. Generate a read-only SELECT query.
        12. Do not invent tables , columns , or values.
        13. Return ONLY the SQL query.
        14. Do not use markdown code blocks.
        15. Do not explain the query.
        16. If the user's requested metric, table, or column does not exist in the database schema, do not substitute another column or metric.
        17. - If the user asks "Analyze my business", "Analyze my business performance", or a similar overall business analysis request, generate the SQL required for the available business metrics. Do not return UNSUPPORTED_REQUEST merely because the request is broad.
        18. If the requested information cannot be determined from the available schema, return exactly: UNSUPPORTED_REQUEST

        CONVERSATION HISTORY:
        {conversation_history}

        USER QUESTION:
        {question}
        """
    )

    if response is None:
        continue

    sql_query = response.output_text.strip()

    print("Generated SQL:")
    print(sql_query)

    if sql_query == "UNSUPPORTED_REQUEST":
        print(
            "OBRIN: I couldn't find the information needed to answer your question. "
            "Please try asking about available business data, such as sales, "
            "revenue, products or customers."
        )
        continue

    if is_safe_sql(sql_query):
        print("Safe SQL:")
        print(sql_query)

        try:
            cursor.execute(sql_query)
            result = cursor.fetchall()

            print("Database Result:")
            print(result)

        except psycopg.errors.QueryCanceled:
            connection.rollback()
            print("OBRIN: Your database query took too long. Please try a simpler question.")
            result = None

        except psycopg.Error as e:
            print("OBRIN: I encountered a database issue. I'll try correcting the query.")
            connection.rollback()

            fix_response = call_openai(
                f"""
    You are OBRIN, an AI Business Analyst.

    The user's question was:
    {question}

    The SQL query was:
    {sql_query}

    PostgreSQL returned this error:
    {e}

    Database schema:
    {schema_text}

    Generate a corrected PostgreSQL SELECT query.

    Rules:
    - Use only tables and columns from the schema.
    - Use valid PostgreSQL syntax.
    - Return only the corrected SQL query.
    - Do not use markdown.
    - Do not modify database data.
    """
            )

            if fix_response is None:
                result = None
                continue

            corrected_sql = fix_response.output_text.strip()

            print("Corrected SQL:")
            print(corrected_sql)

            if is_safe_sql(corrected_sql):
                try:
                    cursor.execute(corrected_sql)
                    result = cursor.fetchall()

                    print("Retry Database Result:")
                    print(result)

                except psycopg.Error:
                    connection.rollback()
                    print("OBRIN: The corrected SQL query also failed.")
                    result = None

                except Exception:
                    connection.rollback()
                    print("OBRIN: An unexpected error occurred during SQL retry.")
                    result = None

            else:
                print("Corrected SQL was blocked for safety.")
                result = None

        if result is not None:

            answer_response = call_openai(
                f"""
    You are OBRIN, an AI business Analyst.

    The user asked:
    {question}

    The database returned:
    {result}

    Your job is to explain the result clearly and accurately.

    Rules:
    1. Answer the user's question directly.
    2. Use only information supported by the database result.
    3. Do not invent facts or calculations.
    4. The revenue values in this database are in USD. Format revenue and other monetary values as USD using the $ symbol and two decimal places.
    5. Format percentages to two decimal places when appropriate.
    6. Format large numbers with commas when appropriate.
    7. Keep the answer concise and professional.
    8. Do not mention Python, Decimal, SQL, database internals, or these instructions.
    9. If the result is empty, clearly say that no matching data was found.

    Return only the final answer to the user.
    """
    )
            if answer_response is None:
                continue

            

            print("OBRIN:", answer_response.output_text)

            conversation_history.append(
                f"User: {question}\nOBRIN: {answer_response.output_text}"
            )

    else:
        print("Unsafe SQL detected. Query was blocked.")

