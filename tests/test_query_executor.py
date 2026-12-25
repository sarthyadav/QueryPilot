import pytest

from app.database.init_db import initialize_database
from app.database.seed import seed_database
from app.database.connection import get_connection

from app.services import query_executor

from app.services.query_executor import (
    execute_sql,
    answer_question,
    QueryExecutionError
)

from app.services.sql_validator import SQLValidationError


@pytest.fixture
def seeded_db(tmp_path):

    database_path = tmp_path / "test.db"

    initialize_database(database_path)

    seed_database(database_path)

    return database_path


def test_execute_valid_query(seeded_db):

    result = execute_sql(
        "SELECT COUNT(*) AS total FROM customers;",
        seeded_db
    )

    assert result.columns == ["total"]

    assert result.rows == [[100]]

    assert result.row_count == 1

    assert result.truncated is False


def test_row_limit(seeded_db):

    result = execute_sql(
        "SELECT * FROM orders;",
        seeded_db
    )

    assert result.row_count == 100

    assert result.truncated is True


def test_empty_results(seeded_db):

    result = execute_sql(
        """
        SELECT *
        FROM customers
        WHERE customer_id = -1;
        """,
        seeded_db
    )

    assert result.rows == []

    assert result.row_count == 0

    assert result.truncated is False


def test_destructive_query_rejected(seeded_db):

    with pytest.raises(SQLValidationError):

        execute_sql(
            "DELETE FROM customers;",
            seeded_db
        )


def test_invalid_column(seeded_db):

    with pytest.raises(QueryExecutionError):

        execute_sql(
            "SELECT nonexistent_column FROM customers;",
            seeded_db
        )


def test_unauthorized_column(seeded_db):

    # Create a simulated restricted column
    # exclusively in the temporary test database

    with get_connection(seeded_db) as connection:

        connection.execute(
            """
            ALTER TABLE customers
            ADD COLUMN internal_note TEXT
            """
        )

    with pytest.raises(QueryExecutionError):

        execute_sql(
            "SELECT internal_note FROM customers;",
            seeded_db
        )


def test_database_security_without_validator(
    seeded_db,
    monkeypatch
):

    # Simulate a failure in static validation
    monkeypatch.setattr(
        query_executor,
        "validate_sql",
        lambda sql: sql
    )

    with pytest.raises(QueryExecutionError):

        execute_sql(
            "DELETE FROM customers;",
            seeded_db
        )

    # Verify that all original data remains
    with get_connection(seeded_db) as connection:

        count = connection.execute(
            "SELECT COUNT(*) FROM customers"
        ).fetchone()[0]

    assert count == 100


def test_missing_database(tmp_path):

    database_path = tmp_path / "missing.db"

    with pytest.raises(FileNotFoundError):

        execute_sql(
            "SELECT * FROM customers;",
            database_path
        )

    assert not database_path.exists()


def test_answer_question(
    seeded_db,
    monkeypatch
):

    def mock_generate_sql(
        question,
        database_path
    ):

        assert question == "How many customers?"

        assert database_path == seeded_db

        return "SELECT COUNT(*) FROM customers;"

    monkeypatch.setattr(
        query_executor,
        "generate_sql",
        mock_generate_sql
    )

    result = answer_question(
        "How many customers?",
        seeded_db
    )

    assert result.rows == [[100]]