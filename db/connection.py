import os
import psycopg
from dotenv import load_dotenv


load_dotenv()


def create_connection():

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
            options=(
                "-c default_transaction_read_only=on "
                "-c statement_timeout=10000"
            ),
            connect_timeout=5
        )

        print("Connected to PostgreSQL successfully!")

        return connection

    except psycopg.OperationalError:
        print("Database connection failed.")
        print("Check your PostgreSQL server, credentials and network.")
        raise SystemExit(1)

    except psycopg.Error:
        print("An unexpected database error occurred.")
        raise SystemExit(1)

    except Exception as e:
        print("an unexpected error occurred while connecting.")
        print("Error type:", type(e).__name__)
        raise SystemExit(1)


def get_database_schema(cursor):

    query = """
    SELECT table_name, column_name
    FROM information_schema.columns
    WHERE table_schema = 'public'
    ORDER BY table_name, ordinal_position;
    """

    cursor.execute(query)
    return cursor.fetchall()

#Business Metrics Function
def get_business_metrics(cursor):

    metrics = {}

    cursor.execute("SELECT SUM(revenue) FROM sales;")
    metrics["total_revenue"] = cursor.fetchone()[0]

    cursor.execute("""
        SELECT product_name, SUM(revenue) AS total_revenue
        FROM sales
        GROUP BY product_name
        ORDER BY total_revenue DESC
        LIMIT 3;
    """)
    metrics["top_products"] = cursor.fetchall()

    cursor.execute("""
        SELECT
            c.customer_id,
            c.customer_name,
            SUM(s.revenue) AS total_revenue
        FROM customers AS c
        JOIN sales AS s
            ON c.customer_id = s.customer_id
        GROUP BY c.customer_id, c.customer_name
        ORDER BY total_revenue DESC
        LIMIT 3;
    """)
    metrics["top_customers"] = cursor.fetchall()

    cursor.execute("""
        SELECT
            DATE_TRUNC('month', sale_date)::date AS month,
            SUM(revenue) AS total_revenue
        FROM sales
        GROUP BY 1
        ORDER BY 1;
    """)
    metrics["monthly_revenue"] = cursor.fetchall()

    cursor.execute("""
        SELECT COUNT(*)
        FROM customers;
    """)
    metrics["total_customers"] = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(DISTINCT customer_id)
        FROM sales;
    """)
    metrics["active_customers"] = cursor.fetchone()[0]


    cursor.execute("""
        SELECT
            COUNT(sales_id),
            COUNT(DISTINCT product_name),
            SUM(quantity),
            AVG(revenue),
            MIN(revenue),
            MAX(revenue),
            MIN(sale_date),
            MAX(sale_date)
        FROM sales;
    """)

    (
        metrics["total_sales"],
        metrics["unique_products"],
        metrics["total_quantity_sold"],
        metrics["average_sale_revenue"],
        metrics["minimum_sale_revenue"],
        metrics["maximum_sale_revenue"],
        metrics["first_sale_date"],
        metrics["latest_sale_date"]
    ) = cursor.fetchone()

    return metrics