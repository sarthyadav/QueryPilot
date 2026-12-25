from pydantic import BaseModel


SQLValue = int | float | str | None


class QueryResult(BaseModel):

    sql: str

    columns: list[str]

    rows: list[list[SQLValue]]

    row_count: int

    truncated: bool