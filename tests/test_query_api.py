import pytest

from fastapi.testclient import TestClient

from app.main import app

from app.api import query_routes

from app.schemas.query_result import QueryResult

from app.services.llm_client import OllamaClientError
from app.services.sql_generator import SQLGenerationError
from app.services.sql_validator import SQLValidationError
from app.services.query_executor import QueryExecutionError


client = TestClient(app)


def test_successful_query(monkeypatch):

    def mock_answer_question(question):

        assert question == "How many customers?"

        return QueryResult(
            sql="SELECT COUNT(*) FROM customers;",
            columns=["COUNT(*)"],
            rows=[[100]],
            row_count=1,
            truncated=False
        )

    monkeypatch.setattr(
        query_routes,
        "answer_question",
        mock_answer_question
    )

    response = client.post(
        "/api/query",
        json={
            "question": "  How many customers?  "
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["rows"] == [[100]]

    assert data["row_count"] == 1

    assert data["truncated"] is False


@pytest.mark.parametrize(
    "payload",
    [
        {"question": ""},
        {"question": "   "},
        {"question": "a" * 1001},
        {"question": 123},
        {
            "question": "How many customers?",
            "unexpected_field": "test"
        }
    ]
)
def test_invalid_request(payload):

    response = client.post(
        "/api/query",
        json=payload
    )

    assert response.status_code == 422

    assert "detail" in response.json()


@pytest.mark.parametrize(
    "error_class, expected_status",
    [
        (SQLGenerationError, 422),
        (SQLValidationError, 422),
        (QueryExecutionError, 422),
        (OllamaClientError, 503),
        (FileNotFoundError, 503)
    ]
)
def test_api_error_handling(
    monkeypatch,
    error_class,
    expected_status
):

    def mock_answer_question(question):

        assert question == "Test question"

        raise error_class(
            "Internal implementation detail"
        )

    monkeypatch.setattr(
        query_routes,
        "answer_question",
        mock_answer_question
    )

    response = client.post(
        "/api/query",
        json={"question": "Test question"}
    )

    assert response.status_code == expected_status

    assert "detail" in response.json()

    # Verify internal error details are not exposed
    assert (
        "Internal implementation detail"
        not in response.text
    )