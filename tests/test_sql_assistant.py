import json

import httpx
import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.api import query_routes
from app.services import sql_assistant
from app.services.sql_assistant import generate_sql_example
from app.services.sql_generator import SQLGenerationError
from frontend.api_client import query_sql_assistant


client = TestClient(app)


# Test 1: General SQL generation

def test_general_sql_generation(monkeypatch):

    expected_sql = (
        "SELECT * FROM employees "
        "ORDER BY salary DESC LIMIT 5;"
    )

    monkeypatch.setattr(
        sql_assistant,
        "generate_text",
        lambda **kwargs: expected_sql
    )

    result = generate_sql_example(
        "Find the five highest paid employees.",
        dialect="mysql"
    )

    assert result == expected_sql


# Test 2: Markdown fence removal

def test_markdown_fence_removal(monkeypatch):

    monkeypatch.setattr(
        sql_assistant,
        "generate_text",
        lambda **kwargs: "```sql\nSELECT * FROM employees;\n```"
    )

    result = generate_sql_example(
        "Show all employees."
    )

    assert result == "SELECT * FROM employees;"


# Test 3: Unsupported question

def test_unsupported_question(monkeypatch):

    monkeypatch.setattr(
        sql_assistant,
        "generate_text",
        lambda **kwargs: "CANNOT_ANSWER"
    )

    with pytest.raises(SQLGenerationError):

        generate_sql_example(
            "Tell me a joke."
        )


# Test 4: Empty question

def test_empty_question():

    with pytest.raises(
        ValueError,
        match="Question must contain 1 to 1000 characters."
    ):

        generate_sql_example("   ")


# Test 5: API integration

def test_sql_assistant_endpoint(monkeypatch):

    expected_sql = "SELECT AVG(salary) FROM employees;"

    def mock_generate_sql_example(question, dialect):

        assert dialect == "postgresql"

        return expected_sql

    monkeypatch.setattr(
        query_routes,
        "generate_sql_example",
        mock_generate_sql_example
    )

    response = client.post(
        "/api/sql-assistant",
        json={
            "question": "Find the average salary.",
            "dialect": "postgresql"
        }
    )

    assert response.status_code == 200
    assert response.json()["sql"] == expected_sql


# Test 6: Invalid SQL dialect

def test_invalid_dialect():

    response = client.post(
        "/api/sql-assistant",
        json={
            "question": "Show all employees.",
            "dialect": "invalid"
        }
    )

    assert response.status_code == 422


# Test 7: Frontend API client

def test_frontend_sql_assistant():

    expected_sql = "SELECT * FROM employees;"

    def handler(request):

        assert request.url.path == "/api/sql-assistant"
        assert request.method == "POST"

        payload = json.loads(request.content)

        assert payload["dialect"] == "mysql"

        return httpx.Response(
            200,
            json={"sql": expected_sql}
        )

    transport = httpx.MockTransport(handler)

    result = query_sql_assistant(
        "Show all employees.",
        dialect="mysql",
        transport=transport
    )

    assert result == expected_sql