from fastapi import FastAPI, Request

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.services.llm_client import OllamaClientError

from app.services.sql_generator import SQLGenerationError

from app.services.sql_validator import SQLValidationError

from app.services.query_executor import QueryExecutionError


ERROR_RESPONSES = {

    RequestValidationError: (
        422,
        "Provide a valid question between 1 and 1000 characters."
    ),

    SQLGenerationError: (
        422,
        "Unable to generate SQL for the supplied question."
    ),

    SQLValidationError: (
        422,
        "The generated SQL violates the query security policy."
    ),

    QueryExecutionError: (
        422,
        "The generated query could not be executed."
    ),

    OllamaClientError: (
        503,
        "The local AI service is currently unavailable."
    ),

    FileNotFoundError: (
        503,
        "The local database is currently unavailable."
    )

}


async def handle_api_error(
    request: Request,
    exc: Exception
) -> JSONResponse:

    status_code, message = ERROR_RESPONSES.get(
        type(exc),
        (500, "An internal application error occurred.")
    )

    return JSONResponse(
        status_code=status_code,
        content={
            "detail": message
        }
    )


def register_exception_handlers(
    app: FastAPI
) -> None:

    for exception_class in ERROR_RESPONSES:

        app.add_exception_handler(
            exception_class,
            handle_api_error
        )