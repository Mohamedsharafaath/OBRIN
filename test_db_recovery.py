from db.connection import create_connection
import psycopg

connection = None
cursor = None

try:
    connection = create_connection()
    cursor = connection.cursor()

    print("\n--- TEST 1: Trigger database error ---")

    try:
        cursor.execute("SELECT * FROM nonexistent_table;")

    except psycopg.Error as e:
        print("Database error successfully triggered.")
        print("Error type:", type(e).__name__)

        connection.rollback()
        print("Transaction rollback completed.")

    print("\n--- TEST 2: Query after rollback ---")

    cursor.execute("SELECT 1;")
    result = cursor.fetchone()

    print("Recovery query result:", result)

    if result == (1,):
        print("\nSUCCESS: Database recovered after query failure.")
    else:
        print("\nFAIL: Recovery test failed.")

finally:
    if cursor is not None:
        cursor.close()

    if connection is not None:
        connection.close()

    print("\nDatabase connection closed.")