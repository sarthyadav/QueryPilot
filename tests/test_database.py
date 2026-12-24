import sqlite3

import pytest

from app.database.connection import get_connection
from app.database.init_db import initialize_database
from app.database.seed import seed_database
from app.database.verify_queries import COMPLETED_REVENUE_SQL


@pytest.fixture
def initialized_db(tmp_path):

    database_path = tmp_path / "test.db"

    initialize_database(database_path)

    return database_path


@pytest.fixture
def seeded_db(initialized_db):

    assert seed_database(initialized_db) is True

    return initialized_db


def get_record_counts(database_path):

    tables = [
        "customers",
        "products",
        "orders",
        "order_items"
    ]

    counts = {}

    with get_connection(database_path) as connection:

        for table in tables:

            count = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            counts[table] = count

    return counts


# Test 1: Verify table creation

def test_initialize_creates_tables(initialized_db):

    with get_connection(initialized_db) as connection:

        rows = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            """
        ).fetchall()

        actual_tables = {
            row["name"] for row in rows
        }

    expected_tables = {
        "customers",
        "products",
        "orders",
        "order_items"
    }

    assert actual_tables == expected_tables


# Test 2: Verify foreign key enforcement

def test_foreign_keys_enabled(initialized_db):

    with get_connection(initialized_db) as connection:

        result = connection.execute(
            "PRAGMA foreign_keys"
        ).fetchone()

        assert result[0] == 1


# Test 3: Verify seeded data

def test_seeded_data_integrity(seeded_db):

    counts = get_record_counts(seeded_db)

    assert counts["customers"] == 100
    assert counts["products"] == 12
    assert counts["orders"] == 500

    assert 500 <= counts["order_items"] <= 2000

    with get_connection(seeded_db) as connection:

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        assert len(violations) == 0

        orders_without_items = connection.execute(
            """
            SELECT COUNT(*)
            FROM orders o
            LEFT JOIN order_items oi
                ON o.order_id = oi.order_id
            WHERE oi.order_item_id IS NULL
            """
        ).fetchone()[0]

        assert orders_without_items == 0


# Test 4: Verify duplicate seeding prevention

def test_seed_does_not_duplicate_records(seeded_db):

    counts_before = get_record_counts(seeded_db)

    result = seed_database(seeded_db)

    counts_after = get_record_counts(seeded_db)

    assert result is False
    assert counts_before == counts_after


# Test 5: Verify initialization preserves data

def test_reinitialization_preserves_data(seeded_db):

    counts_before = get_record_counts(seeded_db)

    initialize_database(seeded_db)

    counts_after = get_record_counts(seeded_db)

    assert counts_before == counts_after


# Test 6: Verify transaction rollback

def test_invalid_foreign_key_rolls_back(initialized_db):

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(initialized_db) as connection:

            # Valid customer insertion
            connection.execute(
                """
                INSERT INTO customers (
                    customer_id,
                    full_name,
                    city,
                    created_at
                )
                VALUES (?, ?, ?, ?)
                """,
                (1, "Test Customer", "Delhi", "2025-01-01")
            )

            # Invalid order: customer 999 does not exist
            connection.execute(
                """
                INSERT INTO orders (
                    order_id,
                    customer_id,
                    order_date,
                    status
                )
                VALUES (?, ?, ?, ?)
                """,
                (1, 999, "2026-01-01", "COMPLETED")
            )

    counts = get_record_counts(initialized_db)

    assert counts["customers"] == 0
    assert counts["orders"] == 0


# Test 7: Verify price constraint

def test_negative_product_price_rejected(initialized_db):

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(initialized_db) as connection:

            connection.execute(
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
                (1, "Test Product", "Electronics", -500, 10)
            )

    counts = get_record_counts(initialized_db)

    assert counts["products"] == 0


# Test 8: Verify completed-order revenue calculation

def test_revenue_excludes_non_completed_orders(
    initialized_db
):

    with get_connection(initialized_db) as connection:

        connection.execute(
            """
            INSERT INTO customers (
                customer_id,
                full_name,
                city,
                created_at
            )
            VALUES (?, ?, ?, ?)
            """,
            (1, "Test Customer", "Delhi", "2025-01-01")
        )

        connection.execute(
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
            (1, "Test Product", "Electronics", 50000, 10)
        )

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
            [
                (1, 1, "2026-01-01", "COMPLETED"),
                (2, 1, "2026-01-02", "PENDING"),
                (3, 1, "2026-01-03", "CANCELLED")
            ]
        )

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
            [
                (1, 1, 2, 50000),
                (2, 1, 3, 50000),
                (3, 1, 4, 50000)
            ]
        )

        result = connection.execute(
            COMPLETED_REVENUE_SQL
        ).fetchone()

        assert result["total_revenue_paise"] == 100000