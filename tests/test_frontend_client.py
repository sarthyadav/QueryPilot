import json

import httpx
import pytest

from frontend.api_client import (
    query_backend,
    FrontendAPIError
)

def test_successful_request():

    def handler(request):

        payload = json.loads(request.content)

        assert request.method == "POST"

        assert request.url.host == "127.0.0.1"

        assert request.url.path == "/api/query"

        assert payload["question"] == (
            "How many customers?"
        )

        return httpx.Response(
            200,
            json={
                "sql": "SELECT COUNT(*) FROM customers;",
                "columns": ["COUNT(*)"],
                "rows": [[100]],
                "row_count": 1,
                "truncated": False
            }
        )

    result = query_backend(
        "How many customers?",
        transport=httpx.MockTransport(handler)
    )

    assert result.rows == [[100]]

@pytest.mark.parametrize(
    "status_code",
    [422, 503]
)
def test_backend_error(status_code):

    def handler(request):

        return httpx.Response(
            status_code,
            json={"detail": "Test error"}
        )

    with pytest.raises(FrontendAPIError):

        query_backend(
            "Test question",
            transport=httpx.MockTransport(handler)
        )

def test_backend_unavailable():

    def handler(request):

        raise httpx.ConnectError(
            "Connection failed",
            request=request
        )

    with pytest.raises(FrontendAPIError):

        query_backend(
            "Test question",
            transport=httpx.MockTransport(handler)
        )

def test_backend_timeout():

    def handler(request):

        raise httpx.ReadTimeout(
            "Request timed out",
            request=request
        )

    with pytest.raises(FrontendAPIError):

        query_backend(
            "Test question",
            transport=httpx.MockTransport(handler)
        )

def test_invalid_backend_response():

    def handler(request):

        return httpx.Response(
            200,
            json={"unexpected": "response"}
        )

    with pytest.raises(FrontendAPIError):

        query_backend(
            "Test question",
            transport=httpx.MockTransport(handler)
        )

def test_inconsistent_backend_response():

    def handler(request):

        return httpx.Response(
            200,
            json={
                "sql": "SELECT COUNT(*) FROM customers;",
                "columns": ["COUNT(*)"],
                "rows": [[100]],
                "row_count": 5,
                "truncated": False
            }
        )

    with pytest.raises(FrontendAPIError):

        query_backend(
            "Test question",
            transport=httpx.MockTransport(handler)
        )