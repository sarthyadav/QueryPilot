import sqlglot

from sqlglot import exp

from sqlglot.errors import (
    ParseError,
    TokenError
)

from app.services.schema_service import ALLOWED_TABLES

from app.services.sql_generator import (
    generate_sql,
    SQLGenerationError
)

from app.services.llm_client import OllamaClientError


MAX_SQL_LENGTH = 5000
MAX_AST_NODES = 250
MAX_TABLE_REFERENCES = 8


ALLOWED_SQL_FUNCTIONS = {
    "count",
    "sum",
    "avg",
    "min",
    "max",
    "coalesce",
    "round",
    "abs",
    "lower",
    "upper",
    "length",
    "trim",
    "substr",
    "substring",
    "strftime",
    "date",
    "datetime",
    "nullif"
}


ALLOWED_NODE_KEYS = {

    # Query structure
    "select",
    "from",
    "table",
    "identifier",
    "column",
    "star",
    "alias",
    "tablealias",
    "literal",
    "null",
    "boolean",

    # SQL clauses
    "where",
    "group",
    "having",
    "order",
    "ordered",
    "limit",
    "offset",
    "distinct",
    "join",
    "paren",
    "subquery",

    # Logical and comparison operations
    "and",
    "or",
    "not",
    "eq",
    "neq",
    "gt",
    "gte",
    "lt",
    "lte",
    "between",
    "in",
    "like",
    "is",
    "exists",

    # Mathematical operations
    "add",
    "sub",
    "mul",
    "div",
    "mod",
    "neg",

    # Functions and related expressions
    "count",
    "sum",
    "avg",
    "min",
    "max",
    "coalesce",
    "round",
    "abs",
    "lower",
    "upper",
    "length",
    "trim",
    "substring",
    "timetostr",
    "tsordstotimestamp",
    "date",
    "tsordstodate",
    "nullif",
    "case",
    "if",
    "cast",
    "datatype"
}


class SQLValidationError(Exception):
    pass


def validate_sql(sql: str) -> str:

    sql = sql.strip()

    # Validate input size
    if not sql or len(sql) > MAX_SQL_LENGTH:

        raise SQLValidationError(
            "SQL is empty or exceeds the permitted length."
        )

    # Parse SQL into syntax trees
    try:

        statements = sqlglot.parse(
            sql,
            read="sqlite"
        )

    except (
        ParseError,
        TokenError,
        RecursionError
    ) as exc:

        raise SQLValidationError(
            "Unable to parse SQL."
        ) from exc

    # Only allow a single SELECT statement
    if (
        len(statements) != 1
        or not isinstance(statements[0], exp.Select)
    ):

        raise SQLValidationError(
            "Only one SELECT statement is permitted."
        )

    tree = statements[0]

    table_count = 0

    # Inspect every node in the syntax tree
    for count, node in enumerate(
        tree.walk(),
        start=1
    ):

        # Restrict query complexity
        if count > MAX_AST_NODES:

            raise SQLValidationError(
                "SQL is too complex."
            )

        # Validate table references
        if isinstance(node, exp.Table):

            table_count += 1

            if (
                not isinstance(node.this, exp.Identifier)
                or node.db
                or node.catalog
                or node.name.lower() not in ALLOWED_TABLES
            ):

                raise SQLValidationError(
                    "Unauthorized table reference."
                )

        # Validate generic function calls
        if isinstance(node, exp.Anonymous):

            if node.name.lower() not in ALLOWED_SQL_FUNCTIONS:

                raise SQLValidationError(
                    "Unauthorized SQL function."
                )

        # Reject unfamiliar AST nodes
        elif node.key not in ALLOWED_NODE_KEYS:

            raise SQLValidationError(
                "Unsupported SQL construct."
            )

    # Require approved business tables
    if not 1 <= table_count <= MAX_TABLE_REFERENCES:

        raise SQLValidationError(
            "Invalid number of table references."
        )

    return sql


def generate_validated_sql(question: str) -> str:

    # Generate an untrusted SQL candidate
    candidate = generate_sql(question)

    # Perform static validation
    return validate_sql(candidate)


if __name__ == "__main__":

    try:

        question = input("Enter your question: ")

        sql = generate_validated_sql(question)

        print("\nSQL passed static validation:\n")
        print(sql)

        print("\nNote: SQL has not been executed.")

    except (
        ValueError,
        SQLGenerationError,
        SQLValidationError,
        OllamaClientError,
        FileNotFoundError
    ) as exc:

        raise SystemExit(str(exc))