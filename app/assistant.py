from db.connection import get_database_schema
from core.schema import build_schema_text
from app.assistant_service import process_question


def run_assistant(connection, cursor):

    conversation_history = []

    schema = get_database_schema(cursor)
    schema_text = build_schema_text(schema)

    print("\nDatabase Schema:")
    print(schema_text)

    while True:

        question = input("\nAsk OBRIN (type 'exit' to quit): ").strip()

        if question.lower() == "exit":
            print("OBRIN: Goodbye!")
            break

        if not question:
            continue

        answer = process_question(
            question,
            connection,
            cursor,
            conversation_history
        )

        print("\nOBRIN:", answer)

        conversation_history.append(
            f"User: {question}\nOBRIN: {answer}"
        )