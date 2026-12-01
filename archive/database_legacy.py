import psycopg
from dotenv import load_dotenv
import os

load_dotenv()



def run_query(cursor, query):
    cursor.execute(query)
    return cursor.fetchall()

# Database Connection
required_settings = [
    "DB_HOST",
    "DB_PORT",
    "DB_NAME",
    "DB_USER",
    "DB_PASSWORD"
]

missing_settings = [
    setting for setting in required_settings
    if not os.getenv(setting)
]

if missing_settings:
    print("Database configuration error.")
    print("Missing settings:", ", ".join(missing_settings))
    raise SystemExit(1)

try:
    connection = psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        options="-c default_transaction_read_only=on",
        connect_timeout=5
    )

    print("Connected to PostgreSQL successfully!")

except psycopg.OperationalError:
    print("Database connection failed.")
    print("Check your PostgreSQL server, credentials and network.")
    raise SystemExit(1)

except psycopg.Error:
     print("An unexpected database error occurred.")
     raise SystemExit(1)

with connection.cursor() as cursor:
    cursor.execute("SHOW default_transaction_read_only")
    print("Default read-only mode:", cursor.fetchone()[0])

    cursor.execute("SHOW transaction_read_only")
    print("Current transaction read-only:", cursor.fetchone()[0])

# Read-only security tests

security_tests = [
    ("INSERT", "INSERT INTO sales (revenue) VALUES (100);"),
    ("UPDATE", "UPDATE sales SET revenue = 100 WHERE sales_id = 1;"),
    ("DELETE", "DELETE FROM sales WHERE sales_id = 1;")
]

print("\nPostgreSQL Read-Only Security Tests")
print("-" * 45)

for test_name, query in security_tests:
    try:
        with connection.cursor() as cursor:
            cursor.execute(query)

        print(f"{test_name}: WARNING - Query was allowed")

    except psycopg.Error as error:
        print(f"{test_name}: BLOCKED - {error.sqlstate}")
        connection.rollback()

print("-" * 45)


print("Connected to PostgreSQL successfully!")

cursor=connection.cursor()

while True:

    question = input("Ask OBRIN (type 'exit' to quit): ").strip().lower()

    if question == "exit":
        break

    if question == "what is the total revenue?":

        query = "SELECT SUM(revenue) FROM sales;"
        rows = run_query(cursor, query)

        print("Total Revenue:", rows[0][0])

    elif question == "how many sales are there?":

        query = "SELECT COUNT(*) FROM sales;"
        rows = run_query(cursor, query)

        print("Total Sales:", rows[0][0])

    elif question == "which product generated the most revenue?":

        query = """
        SELECT product_name, SUM(revenue) AS total_revenue
        FROM sales
        GROUP BY product_name
        ORDER BY total_revenue DESC
        LIMIT 1;
        """

        rows = run_query(cursor, query)

        print("Top Product:", rows[0][0])
        print("Revenue:", rows[0][1])

    else:
        print("I don't know how to answer that yet.")


cursor.close()
connection.close()
