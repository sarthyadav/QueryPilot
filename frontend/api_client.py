import httpx
from app.schemas.query_request import SQLAssistantResponse
from app.schemas.query_result import QueryResult


API_URL = "http://127.0.0.1:8000/api/query"

API_TIMEOUT = 150.0


class FrontendAPIError(Exception):
    pass


def query_backend(
    question: str,
    *,
    transport: httpx.BaseTransport | None = None
) -> QueryResult:

    question = question.strip()

    if not question or len(question) > 1000:

        raise ValueError(
            "Enter a question between 1 and 1000 characters."
        )

    try:

        with httpx.Client(
            timeout=httpx.Timeout(
                API_TIMEOUT,
                connect=5.0
            ),
            transport=transport,
            trust_env=False,
            follow_redirects=False
        ) as client:

            response = client.post(
                API_URL,
                json={"question": question}
            )

            response.raise_for_status()

    except httpx.TimeoutException:

        raise FrontendAPIError(
            "The request took too long. Try again."
        ) from None

    except httpx.HTTPStatusError as exc:

        if exc.response.status_code == 422:

            message = (
                "Unable to process the question. "
                "Try rephrasing it."
            )

        elif exc.response.status_code == 503:

            message = (
                "Ollama or the database is unavailable."
            )

        else:

            message = "The backend returned an error."

        raise FrontendAPIError(message) from None

    except httpx.RequestError:

        raise FrontendAPIError(
            "Unable to connect to the QueryPilot backend."
        ) from None

    try:

        result = QueryResult.model_validate(
            response.json()
        )

    except ValueError:

        raise FrontendAPIError(
            "The backend returned an invalid response."
        ) from None

    if (
        result.row_count != len(result.rows)
        or any(
            len(row) != len(result.columns)
            for row in result.rows
        )
    ):

        raise FrontendAPIError(
            "The backend returned inconsistent results."
        )

    return result

def query_sql_assistant(
    question: str,
    dialect: str = "mysql",
    *,
    transport: httpx.BaseTransport | None = None,
) -> str:

    try:
        with httpx.Client(
            timeout=150.0,
            transport=transport,
            trust_env=False,
            follow_redirects=False,
        ) as client:

            response = client.post(
                "http://127.0.0.1:8000/api/sql-assistant",
                json={
                    "question": question,
                    "dialect": dialect,
                },
            )

            response.raise_for_status()

    except httpx.HTTPStatusError as exc:

        if exc.response.status_code == 422:
            raise FrontendAPIError(
                "Unable to generate SQL. Try rephrasing your question."
            ) from None

        if exc.response.status_code == 503:
            raise FrontendAPIError(
                "The AI service is currently unavailable."
            ) from None

        raise FrontendAPIError(
            "The backend returned an unexpected error."
        ) from None

    except httpx.TimeoutException:
        raise FrontendAPIError(
            "The request timed out. Please try again."
        ) from None

    except httpx.RequestError:
        raise FrontendAPIError(
            "Unable to connect to the backend."
        ) from None

    try:
        result = SQLAssistantResponse.model_validate(
            response.json()
        )

    except ValueError:
        raise FrontendAPIError(
            "The backend returned an invalid response."
        ) from None

    return result.sql