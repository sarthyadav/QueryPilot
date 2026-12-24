import random

from datetime import date, timedelta
from pathlib import Path

from app.core.config import DATABASE_PATH
from app.database.connection import get_connection


CUSTOMER_COUNT = 100
ORDER_COUNT = 500
RANDOM_SEED = 42

CITIES = [
    "Hyderabad",
    "Chandigarh",
    "Delhi",
    "Mumbai",
    "Bengaluru",
    "Pune"
]

PRODUCT_CATALOG = [
    ("Wireless Mouse", "Electronics", 59900),
    ("Keyboard", "Electronics", 149900),
    ("Headphones", "Electronics", 199900),
    ("USB Cable", "Electronics", 29900),

    ("Dumbbells", "Fitness", 249900),
    ("Yoga Mat", "Fitness", 89900),
    ("Resistance Bands", "Fitness", 69900),
    ("Skipping Rope", "Fitness", 39900),

    ("Water Bottle", "Home and Living", 49900),
    ("Coffee Mug", "Home and Living", 34900),
    ("Desk Lamp", "Home and Living", 129900),
    ("Storage Box", "Home and Living", 79900)
]


def random_date(
    rng: random.Random,
    start_date: date,
    end_date: date
) -> str:

    total_days = (end_date - start_date).days

    generated_date = start_date + timedelta(
        days=rng.randint(0, total_days)
    )

    return generated_date.isoformat()


def generate_customers(rng: random.Random) -> list:

    customers = []

    for customer_id in range(1, CUSTOMER_COUNT + 1):

        customer = (
            customer_id,
            f"Demo Customer {customer_id:03d}",
            rng.choice(CITIES),
            random_date(
                rng,
                date(2025, 1, 1),
                date(2025, 12, 31)
            )
        )

        customers.append(customer)

    return customers


def generate_products(rng: random.Random) -> list:

    products = []

    for product_id, product in enumerate(
        PRODUCT_CATALOG,
        start=1
    ):

        product_name, category, price = product

        products.append((
            product_id,
            product_name,
            category,
            price,
            rng.randint(20, 200)
        ))

    return products


def generate_orders(rng: random.Random) -> list:

    orders = []

    for order_id in range(1, ORDER_COUNT + 1):

        status = rng.choices(
            ["PENDING", "COMPLETED", "CANCELLED"],
            weights=[15, 75, 10],
            k=1
        )[0]

        order = (
            order_id,
            rng.randint(1, CUSTOMER_COUNT),
            random_date(
                rng,
                date(2026, 1, 1),
                date(2026, 12, 24)
            ),
            status
        )

        orders.append(order)

    return orders


def generate_order_items(
    rng: random.Random,
    products: list
) -> list:

    order_items = []

    for order_id in range(1, ORDER_COUNT + 1):

        selected_products = rng.sample(
            products,
            k=rng.randint(1, 4)
        )

        for product in selected_products:

            product_id = product[0]
            current_price = product[3]

            # Simulate historical purchase discounts
            price_percentage = rng.choice(
                [90, 95, 100, 100, 100]
            )

            unit_price = (
                current_price * price_percentage
            ) // 100

            order_item = (
                order_id,
                product_id,
                rng.randint(1, 5),
                unit_price
            )

            order_items.append(order_item)

    return order_items


def seed_database(
    database_path: Path = DATABASE_PATH
) -> bool:

    # Create an independent, reproducible random generator
    rng = random.Random(RANDOM_SEED)

    with get_connection(database_path) as connection:

        # Prevent concurrent seeding operations
        connection.execute("BEGIN IMMEDIATE")

        # Refuse to overwrite or duplicate existing data
        tables = [
            "customers",
            "products",
            "orders",
            "order_items"
        ]

        for table in tables:

            count = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            if count > 0:
                return False

        # Generate synthetic records
        customers = generate_customers(rng)
        products = generate_products(rng)
        orders = generate_orders(rng)

        order_items = generate_order_items(
            rng,
            products
        )

        # Insert customer records
        connection.executemany(
            """
            INSERT INTO customers (
                customer_id,
                full_name,
                city,
                created_at
            )
            VALUES (?, ?, ?, ?)
            """,
            customers
        )

        # Insert product records
        connection.executemany(
            """
            INSERT INTO products (
                product_id,
                product_name,
                category,
                price_paise,
                stock_quantity
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            products
        )

        # Insert order records
        connection.executemany(
            """
            INSERT INTO orders (
                order_id,
                customer_id,
                order_date,
                status
            )
            VALUES (?, ?, ?, ?)
            """,
            orders
        )

        # Insert individual order items
        connection.executemany(
            """
            INSERT INTO order_items (
                order_id,
                product_id,
                quantity,
                unit_price_paise
            )
            VALUES (?, ?, ?, ?)
            """,
            order_items
        )

    print(f"Customers inserted: {len(customers)}")
    print(f"Products inserted: {len(products)}")
    print(f"Orders inserted: {len(orders)}")
    print(f"Order items inserted: {len(order_items)}")

    return True


if __name__ == "__main__":

    if seed_database():
        print("Database seeded successfully.")
    else:
        print("Seeding skipped: database already contains data.")