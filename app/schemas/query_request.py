from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    StringConstraints
)


class QueryRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    question: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=1000,
            strict=True
        )
    ]


class ErrorResponse(BaseModel):

    detail: str

SQLDialect = Literal[
    "mysql",
    "postgresql",
    "sqlite"
]


class SQLAssistantRequest(QueryRequest):

    dialect: SQLDialect = "mysql"


class SQLAssistantResponse(BaseModel):

    sql: str