from db.connection import create_connection

connection = None
cursor = None

try:
    connection = create_connection()
    cursor = connection.cursor()

    print("\n--- EMPTY RESULT TEST ---")

    cursor.execute("""
        SELECT *
        FROM sales
        WHERE product_name = 'ProductThatDoesNotExist';
    """)

    results = cursor.fetchall()

    print("Results:", results)

    if results == []:
        print("SUCCESS: Empty results handled correctly.")
    else:
        print("Unexpected data returned.")

finally:
    if cursor is not None:
        cursor.close()

    if connection is not None:
        connection.close()

    print("Database connection closed.")