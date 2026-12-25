import json

import httpx
import pytest

from app.core.config import OLLAMA_MODEL

from app.services.llm_client import (
    generate_text,
    OllamaClientError
)


def test_successful_generation():

    def handler(request):

        payload = json.loads(request.content)

        assert request.method == "POST"
        assert request.url.host == "127.0.0.1"
        assert request.url.path == "/api/generate"

        assert payload["model"] == OLLAMA_MODEL
        assert payload["prompt"] == "What is SQL?"
        assert payload["system"] == "Answer briefly."
        assert payload["stream"] is False

        return httpx.Response(
            200,
            json={
                "response": "SQL is a database language."
            }
        )

    transport = httpx.MockTransport(handler)

    result = generate_text(
        "What is SQL?",
        system_prompt="Answer briefly.",
        transport=transport
    )

    assert result == "SQL is a database language."


def test_empty_prompt():

    with pytest.raises(ValueError):

        generate_text("   ")


def test_http_error():

    def handler(request):

        return httpx.Response(500)

    transport = httpx.MockTransport(handler)

    with pytest.raises(OllamaClientError):

        generate_text(
            "Test prompt",
            transport=transport
        )


def test_timeout():

    def handler(request):

        raise httpx.ReadTimeout(
            "Request timed out",
            request=request
        )

    transport = httpx.MockTransport(handler)

    with pytest.raises(OllamaClientError):

        generate_text(
            "Test prompt",
            transport=transport
        )


def test_connection_error():

    def handler(request):

        raise httpx.ConnectError(
            "Connection failed",
            request=request
        )

    transport = httpx.MockTransport(handler)

    with pytest.raises(OllamaClientError):

        generate_text(
            "Test prompt",
            transport=transport
        )


def test_invalid_json_response():

    def handler(request):

        return httpx.Response(
            200,
            text="Invalid JSON response"
        )

    transport = httpx.MockTransport(handler)

    with pytest.raises(OllamaClientError):

        generate_text(
            "Test prompt",
            transport=transport
        )


def test_empty_model_response():

    def handler(request):

        return httpx.Response(
            200,
            json={"response": ""}
        )

    transport = httpx.MockTransport(handler)

    with pytest.raises(OllamaClientError):

        generate_text(
            "Test prompt",
            transport=transport
        )