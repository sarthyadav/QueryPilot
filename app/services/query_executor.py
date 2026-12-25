import sqlite3
import math

from pathlib import Path
from contextlib import closing
from time import monotonic

from app.core.config import DATABASE_PATH
from app.schemas.query_result import QueryResult

from app.services.schema_service import ALLOWED_TABLES

from app.services.sql_validator import (
    validate_sql,
    SQLValidationError,
    ALLOWED_SQL_FUNCTIONS
)

from app.services.sql_generator import (
    generate_sql,
    SQLGenerationError
)

from app.services.llm_client import OllamaClientError


MAX_RESULT_ROWS = 100
MAX_QUERY_SECONDS = 3.0
PROGRESS_STEPS = 1000


ALLOWED_COLUMNS = {

    "customers": {
        "customer_id",
        "full_name",
        "city",
        "created_at"
    },

    "products": {
        "product_id",
        "product_name",
        "category",
        "price_paise",
        "stock_quantity"
    },

    "orders": {
        "order_id",
        "customer_id",
        "order_date",
        "status"
    },

    "order_items": {
        "order_item_id",
        "order_id",
        "product_id",
        "quantity",
        "unit_price_paise"
    }

}


class QueryExecutionError(Exception):
    pass


def database_authorizer(
    action,
    arg1,
    arg2,
    database_name,
    source
):

    # Do not authorize operations originating
    # from views or triggers
    if source is not None:

        return sqlite3.SQLITE_DENY

    # Permit SELECT operations
    if action == sqlite3.SQLITE_SELECT:

        return sqlite3.SQLITE_OK

    # Restrict table and column access
    if action == sqlite3.SQLITE_READ:

        table = (arg1 or "").lower()
        column = (arg2 or "").lower()

        if table not in ALLOWED_TABLES:

            return sqlite3.SQLITE_DENY

        # COUNT(*) can generate a read authorization
        # request without a specific column name
        if (
            arg2 == ""
            and database_name in ("main", None)
        ):

            return sqlite3.SQLITE_OK

        if (
            database_name == "main"
            and column in ALLOWED_COLUMNS.get(table, set())
        ):

            return sqlite3.SQLITE_OK

        return sqlite3.SQLITE_DENY

    # Restrict SQL functions
    if action == sqlite3.SQLITE_FUNCTION:

        function_name = (arg2 or "").lower()

        allowed_functions = (
            ALLOWED_SQL_FUNCTIONS | {"like"}
        )

        if function_name in allowed_functions:

            return sqlite3.SQLITE_OK

        return sqlite3.SQLITE_DENY

    # Deny all other database operations
    return sqlite3.SQLITE_DENY


def execute_sql(
    sql: str,
    database_path: Path = DATABASE_PATH
) -> QueryResult:

    # Always validate before attempting execution
    validated_sql = validate_sql(sql)

    if not database_path.is_file():

        raise FileNotFoundError(
            "Database not found."
        )

    database_uri = (
        database_path.resolve().as_uri() + "?mode=ro"
    )

    try:

        with closing(
            sqlite3.connect(
                database_uri,
                uri=True,
                timeout=1.0,
                cached_statements=0
            )
        ) as connection:

            # Apply trusted security configuration
            connection.execute(
                "PRAGMA trusted_schema = OFF"
            )

            connection.execute(
                "PRAGMA query_only = ON"
            )

            # Restrict database resources
            connection.setlimit(
                sqlite3.SQLITE_LIMIT_ATTACHED,
                0
            )

            connection.setlimit(
                sqlite3.SQLITE_LIMIT_LENGTH,
                32768
            )

            connection.setlimit(
                sqlite3.SQLITE_LIMIT_COLUMN,
                50
            )

            connection.setlimit(
                sqlite3.SQLITE_LIMIT_SQL_LENGTH,
                20000
            )

            # Install database-level authorization
            connection.set_authorizer(
                database_authorizer
            )

            # Establish an execution deadline
            deadline = monotonic() + MAX_QUERY_SECONDS

            def progress_handler():

                return int(monotonic() >= deadline)

            connection.set_progress_handler(
                progress_handler,
                PROGRESS_STEPS
            )

            # Execute exactly one validated query
            cursor = connection.execute(validated_sql)

            # Extract result column names
            columns = [
                column[0]
                for column in cursor.description
            ]

            # Fetch one additional row to detect truncation
            fetched_rows = cursor.fetchmany(
                MAX_RESULT_ROWS + 1
            )

            if monotonic() >= deadline:

                raise QueryExecutionError(
                    "Query execution timed out."
                )

            truncated = (
                len(fetched_rows) > MAX_RESULT_ROWS
            )

            rows = [
                list(row)
                for row in fetched_rows[:MAX_RESULT_ROWS]
            ]

            # Ensure result values are JSON-compatible
            for row in rows:

                for value in row:

                    if value is None:
                        continue

                    if not isinstance(
                        value,
                        (str, int, float)
                    ):

                        raise QueryExecutionError(
                            "Unsupported result data type."
                        )

                    if (
                        isinstance(value, float)
                        and not math.isfinite(value)
                    ):

                        raise QueryExecutionError(
                            "Invalid numeric result."
                        )

            return QueryResult(
                sql=validated_sql,
                columns=columns,
                rows=rows,
                row_count=len(rows),
                truncated=truncated
            )

    except sqlite3.Error as exc:

        if getattr(
            exc,
            "sqlite_errorcode",
            None
        ) == sqlite3.SQLITE_INTERRUPT:

            raise QueryExecutionError(
                "Query execution timed out."
            ) from None

        raise QueryExecutionError(
            "Query could not be executed or was "
            "rejected by database security."
        ) from None


def answer_question(
    question: str,
    database_path: Path = DATABASE_PATH
) -> QueryResult:

    candidate = generate_sql(
        question,
        database_path=database_path
    )

    return execute_sql(
        candidate,
        database_path=database_path
    )


if __name__ == "__main__":

    try:

        question = input("Enter your question: ")

        result = answer_question(question)

        print("\nQuery result:\n")

        print(result.model_dump_json(indent=2))

    except (
        ValueError,
        SQLGenerationError,
        SQLValidationError,
        QueryExecutionError,
        OllamaClientError,
        FileNotFoundError
    ) as exc:

        raise SystemExit(str(exc))