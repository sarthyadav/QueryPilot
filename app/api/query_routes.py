from fastapi import APIRouter

from app.schemas.query_request import (
    QueryRequest,
    ErrorResponse
)

from app.schemas.query_result import QueryResult

from app.services.query_executor import answer_question


router = APIRouter(
    prefix="/api",
    tags=["Queries"]
)


@router.post(
    "/query",
    response_model=QueryResult,
    responses={
        422: {"model": ErrorResponse},
        503: {"model": ErrorResponse}
    }
)
def execute_query(
    request: QueryRequest
) -> QueryResult:

    return answer_question(
        request.question
    )