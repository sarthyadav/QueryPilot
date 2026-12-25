import pytest

from app.services import sql_validator

from app.services.sql_validator import (
    validate_sql,
    generate_validated_sql,
    SQLValidationError
)


# Valid SQL queries

@pytest.mark.parametrize(
    "sql",
    [
        "SELECT COUNT(*) FROM customers WHERE city='Delhi';",

        """
        SELECT p.category,
               SUM(oi.quantity * oi.unit_price_paise)
        FROM products p
        JOIN order_items oi
            ON p.product_id = oi.product_id
        GROUP BY p.category;
        """,

        """
        SELECT strftime('%Y-%m', order_date),
               COUNT(*)
        FROM orders
        GROUP BY 1;
        """,

        """
        SELECT *
        FROM customers
        WHERE customer_id IN (
            SELECT customer_id FROM orders
        );
        """,

        """
        SELECT *
        FROM customers
        WHERE city = 'DELETE; DROP TABLE';
        """,

        """
        SELECT COALESCE(
            SUM(quantity * unit_price_paise),
            0
        )
        FROM order_items;
        """,

        """
        SELECT DISTINCT city
        FROM customers
        ORDER BY city
        LIMIT 5;
        """,

        """
        SELECT ROUND(AVG(price_paise) / 100.0, 2)
        FROM products;
        """
    ]
)
def test_valid_sql_accepted(sql):

    assert validate_sql(sql) == sql.strip()


# Invalid or unsupported SQL queries

@pytest.mark.parametrize(
    "sql",
    [
        "",

        "DELETE FROM customers;",

        "UPDATE products SET price_paise = 1;",

        "DROP TABLE orders;",

        "SELECT * FROM customers; DELETE FROM customers;",

        "SELECT * FROM sqlite_master;",

        "SELECT * FROM private_records;",

        "SELECT * FROM main.customers;",

        "SELECT * FROM pragma_table_info('customers');",

        "SELECT load_extension('test') FROM customers;",

        "SELECT readfile('test') FROM customers;",

        """
        WITH t AS (
            SELECT * FROM customers
        )
        SELECT * FROM t;
        """,

        """
        SELECT * FROM customers
        UNION
        SELECT * FROM customers;
        """,

        "SELECT * FROM",

        """
        SELECT *
        FROM customers
        WHERE customer_id IN (
            SELECT id FROM private_records
        );
        """,

        "PRAGMA table_info(customers);",

        "ATTACH DATABASE 'other.db' AS other;",

        "SELECT * INTO backup FROM customers;",

        "SELECT 1;"
    ]
)
def test_invalid_sql_rejected(sql):

    with pytest.raises(SQLValidationError):

        validate_sql(sql)


# Integrated pipeline: valid generated SQL

def test_generated_valid_sql(monkeypatch):

    def mock_generate_sql(question):

        assert question == "How many customers?"

        return "SELECT COUNT(*) FROM customers;"

    monkeypatch.setattr(
        sql_validator,
        "generate_sql",
        mock_generate_sql
    )

    result = generate_validated_sql(
        "How many customers?"
    )

    assert result == "SELECT COUNT(*) FROM customers;"


# Integrated pipeline: unsafe generated SQL

def test_generated_unsafe_sql(monkeypatch):

    def mock_generate_sql(question):

        assert question == "Test question"

        return "DELETE FROM customers;"

    monkeypatch.setattr(
        sql_validator,
        "generate_sql",
        mock_generate_sql
    )

    with pytest.raises(SQLValidationError):

        generate_validated_sql("Test question")