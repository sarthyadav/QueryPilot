import pytest

from app.database.init_db import initialize_database
from app.database.connection import get_connection
from app.services.schema_service import get_database_schema


@pytest.fixture
def initialized_db(tmp_path):

    database_path = tmp_path / "test.db"

    initialize_database(database_path)

    return database_path


def test_schema_contains_expected_tables(initialized_db):

    schema = get_database_schema(initialized_db)

    table_names = {
        table.name for table in schema.tables
    }

    assert table_names == {
        "customers",
        "products",
        "orders",
        "order_items"
    }


def test_column_metadata(initialized_db):

    schema = get_database_schema(initialized_db)

    customers = next(
        table for table in schema.tables
        if table.name == "customers"
    )

    columns = {
        column.name: column
        for column in customers.columns
    }

    assert columns["customer_id"].data_type == "INTEGER"

    assert columns[
        "customer_id"
    ].primary_key_position == 1

    assert columns["full_name"].declared_not_null is True


def test_foreign_key_metadata(initialized_db):

    schema = get_database_schema(initialized_db)

    orders = next(
        table for table in schema.tables
        if table.name == "orders"
    )

    assert any(
        fk.column_name == "customer_id"
        and fk.referenced_table == "customers"
        and fk.referenced_column == "customer_id"
        for fk in orders.foreign_keys
    )


def test_unauthorized_table_is_excluded(initialized_db):

    with get_connection(initialized_db) as connection:

        connection.execute(
            """
            CREATE TABLE private_records (
                id INTEGER PRIMARY KEY
            )
            """
        )

    schema = get_database_schema(initialized_db)

    table_names = {
        table.name for table in schema.tables
    }

    assert "private_records" not in table_names


def test_missing_database(tmp_path):

    missing_database = tmp_path / "missing.db"

    with pytest.raises(FileNotFoundError):

        get_database_schema(missing_database)

    assert not missing_database.exists()