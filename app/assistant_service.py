from db.connection import get_database_schema, get_business_metrics
from core.ai_engine import call_openai, generate_business_insights
from core.schema import build_schema_text
from core.query_engine import generate_sql, execute_query


def process_question(question, connection, cursor, conversation_history):

    # Business analysis
    if question.lower() == "analyze my business":

        metrics = get_business_metrics(cursor)
        insights = generate_business_insights(metrics)

        if insights is None:
            return "Business analysis is temporarily unavailable."

        return insights

    # Load database schema
    schema = get_database_schema(cursor)
    schema_text = build_schema_text(schema)

    # Generate SQL
    sql_query = generate_sql(
        question,
        schema_text,
        conversation_history
    )

    if sql_query is None:
        return "I couldn't generate a query. Please try again."

    if sql_query == "UNSUPPORTED_REQUEST":
        return (
            "I couldn't find the information needed to answer your question. "
            "Please ask about available business data."
        )

    # Execute SQL
    result = execute_query(
        cursor,
        connection,
        question,
        sql_query,
        schema_text
    )

    if result is None:
        return "I couldn't retrieve the requested information."

    # Generate final answer
    answer_response = call_openai(
        f"""
        You are OBRIN, an AI business analyst.

        The user asked:
        {question}

        The database returned:
        {result}

        Explain the result accurately and concisely.

        Rules:
        1. Use only information supported by the database result.
        2. Do not invent facts, values, dates or calculations.
        3. Format monetary values as USD using $ and two decimal places.
        4. Format percentages to two decimal places when appropriate.
        5. Do not mention Python, Decimal, SQL or database internals.
        6. If the result is empty, say that no matching data was found.
        7. Interpret dates according to their actual time granularity.
            A month-level date such as August 2026 represents the entire month,
            not August 1, 2026.
        8. If a result contains NULL for a metric, explain that the value
            is unavailable. Do not treat NULL as zero.
        9. If previous-period data is NULL, explain that growth cannot
            be calculated because the comparison value is unavailable.
        10. Clearly distinguish monthly revenue from daily revenue.
        11. Never describe a monthly aggregate as a single-day value.
        Return only the final answer.
        """
    )

    if answer_response is None:
        return "I couldn't generate an explanation. Please try again."

    return answer_response.output_text