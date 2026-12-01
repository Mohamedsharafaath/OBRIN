from dotenv import load_dotenv
from db.connection import create_connection
from app.assistant import run_assistant


def main():

    load_dotenv()

    connection = create_connection()
    cursor = None

    try:

        cursor = connection.cursor()

        current_user = connection.execute(
            "SELECT current_user"
        ).fetchone()[0]

        print("Connected database user:", current_user)

        cursor.execute("SHOW statement_timeout")
        print("Database query timeout:", cursor.fetchone()[0])

        run_assistant(connection, cursor)

    finally:

        if cursor is not None:
            cursor.close()

        connection.close()

        print("Database connection closed.")


if __name__ == "__main__":
    main()