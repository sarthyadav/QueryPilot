import pytest

from app.database.init_db import initialize_database

from app.services import sql_generator

from app.services.sql_generator import (
    generate_sql,
    process_sql_response,
    SQLGenerationError
)


@pytest.fixture
def initialized_db(tmp_path):

    database_path = tmp_path / "test.db"

    initialize_database(database_path)

    return database_path


# Test 1: Schema-aware SQL generation

def test_schema_aware_generation(
    initialized_db,
    monkeypatch
):

    expected_sql = (
        "SELECT COUNT(*) FROM customers;"
    )

    def mock_generate_text(prompt, system_prompt=None):

        assert prompt == "How many customers are there?"

        assert "customers" in system_prompt
        assert "customer_id" in system_prompt
        assert "order_items" in system_prompt
        assert "unit_price_paise" in system_prompt
        assert "COMPLETED" in system_prompt

        return expected_sql

    monkeypatch.setattr(
        sql_generator,
        "generate_text",
        mock_generate_text
    )

    result = generate_sql(
        "How many customers are there?",
        database_path=initialized_db
    )

    assert result == expected_sql


# Test 2: Markdown fence removal

def test_markdown_fence_removal():

    response = (
        "```sql\n"
        "SELECT * FROM customers;\n"
        "```"
    )

    result = process_sql_response(response)

    assert result == "SELECT * FROM customers;"


# Test 3: Unsupported question

def test_cannot_answer_response():

    with pytest.raises(SQLGenerationError):

        process_sql_response("CANNOT_ANSWER")


# Test 4: Empty question

def test_empty_question():

    with pytest.raises(ValueError):

        generate_sql("   ")


# Test 5: Excessively long question

def test_question_length_limit():

    question = "a" * 1001

    with pytest.raises(ValueError):

        generate_sql(question)


# Test 6: Invalid response

def test_non_sql_response():

    with pytest.raises(SQLGenerationError):

        process_sql_response(
            "Here is some information about customers."
        )


# Test 7: Malformed Markdown

def test_malformed_markdown_response():

    with pytest.raises(SQLGenerationError):

        process_sql_response(
            "```sql\nSELECT * FROM customers;"
        )


# Test 8: SQL generation does not execute SQL

def test_generated_sql_is_not_executed(
    initialized_db,
    monkeypatch
):

    invalid_sql = (
        "SELECT nonexistent_column FROM customers;"
    )

    def mock_generate_text(prompt, system_prompt=None):

        return invalid_sql

    monkeypatch.setattr(
        sql_generator,
        "generate_text",
        mock_generate_text
    )

    result = generate_sql(
        "Retrieve customer information.",
        database_path=initialized_db
    )

    assert result == invalid_sql
