import psycopg

from core.ai_engine import call_openai
from core.sql_validator import is_safe_sql


def generate_sql(question, schema_text, conversation_history):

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
        12. Do not invent tables, columns, or values.
        13. Return ONLY the SQL query.
        14. Do not use markdown code blocks.
        15. Do not explain the query.
        16. If the user's requested metric, table, or column does not exist in the database schema, do not substitute another column or metric.
        17. If the user asks for overall business analysis, generate SQL for available business metrics.
        18. Do not reject a question merely because its complete answer cannot
            be determined from the available data. Generate SQL to investigate
            the relevant available data whenever possible. Return UNSUPPORTED_REQUEST
            only when the question cannot reasonably be investigated using
            the available schema.

        CONVERSATION HISTORY:
        {conversation_history}

        USER QUESTION:
        {question}
        """
    )

    if response is None:
        return None

    return response.output_text.strip()

def execute_query(cursor, connection, question, sql_query, schema_text):

    print("Generated SQL for validation:")
    print(sql_query)

    if not is_safe_sql(sql_query):
        print("Unsafe SQL detected. Query was blocked.")
        return None

    print("Safe SQL:")
    print(sql_query)

    try:
        cursor.execute(sql_query)
        result = cursor.fetchall()

        print("Database Result:")
        print(result)

        return result

    except psycopg.errors.QueryCanceled:
        connection.rollback()
        print("OBRIN: Your database query took too long. Please try a simpler question.")
        return None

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
            return None

        corrected_sql = fix_response.output_text.strip()

        print("Corrected SQL:")
        print(corrected_sql)

        if not is_safe_sql(corrected_sql):
            print("Corrected SQL was blocked for safety.")
            return None

        try:
            cursor.execute(corrected_sql)
            result = cursor.fetchall()

            print("Retry Database Result:")
            print(result)

            return result

        except psycopg.Error:
            connection.rollback()
            print("OBRIN: The corrected SQL query also failed.")
            return None

        except Exception:
            connection.rollback()
            print("OBRIN: An unexpected error occurred during SQL retry.")
            return None