import httpx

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