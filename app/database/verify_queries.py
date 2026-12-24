from pathlib import Path

from app.core.config import DATABASE_PATH
from app.database.connection import get_connection


COMPLETED_REVENUE_SQL = """
    SELECT COALESCE(
        SUM(oi.quantity * oi.unit_price_paise),
        0
    ) AS total_revenue_paise
    FROM orders o
    JOIN order_items oi
        ON o.order_id = oi.order_id
    WHERE o.status = 'COMPLETED'
"""


BUSINESS_QUERIES = [

    (
        "Customers by city",
        """
        SELECT city, COUNT(*) AS total_customers
        FROM customers
        GROUP BY city
        ORDER BY total_customers DESC, city
        """
    ),

    (
        "Orders by status",
        """
        SELECT status, COUNT(*) AS total_orders
        FROM orders
        GROUP BY status
        ORDER BY total_orders DESC, status
        """
    ),

    (
        "Total revenue from completed orders",
        COMPLETED_REVENUE_SQL
    ),

    (
        "Revenue by product category",
        """
        SELECT
            p.category,
            SUM(
                oi.quantity * oi.unit_price_paise
            ) AS revenue_paise

        FROM order_items oi

        JOIN products p
            ON oi.product_id = p.product_id

        JOIN orders o
            ON oi.order_id = o.order_id

        WHERE o.status = 'COMPLETED'

        GROUP BY p.category

        ORDER BY revenue_paise DESC, p.category
        """
    ),

    (
        "Top five customers by spending",
        """
        SELECT
            c.customer_id,
            c.full_name,
            SUM(
                oi.quantity * oi.unit_price_paise
            ) AS total_spent_paise

        FROM customers c

        JOIN orders o
            ON c.customer_id = o.customer_id

        JOIN order_items oi
            ON o.order_id = oi.order_id

        WHERE o.status = 'COMPLETED'

        GROUP BY c.customer_id, c.full_name

        ORDER BY
            total_spent_paise DESC,
            c.customer_id

        LIMIT 5
        """
    ),

    (
        "Monthly completed-order revenue",
        """
        SELECT
            strftime(
                '%Y-%m',
                o.order_date
            ) AS month,

            SUM(
                oi.quantity * oi.unit_price_paise
            ) AS revenue_paise

        FROM orders o

        JOIN order_items oi
            ON o.order_id = oi.order_id

        WHERE o.status = 'COMPLETED'

        GROUP BY month

        ORDER BY month
        """
    )

]


def verify_queries(
    database_path: Path = DATABASE_PATH
) -> None:

    if not database_path.is_file():
        raise FileNotFoundError(
            "Database not found. Initialize and seed it first."
        )

    with get_connection(database_path) as connection:

        # Prevent ordinary database writes during verification
        connection.execute("PRAGMA query_only = ON")

        for title, query in BUSINESS_QUERIES:

            print(f"\n{title}")
            print("-" * 50)

            rows = connection.execute(query).fetchall()

            for row in rows:
                print(dict(row))


if __name__ == "__main__":
    verify_queries()