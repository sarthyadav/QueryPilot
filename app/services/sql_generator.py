import re

from pathlib import Path

from app.core.config import DATABASE_PATH

from app.services.schema_service import get_database_schema

from app.services.prompt_builder import build_system_prompt

from app.services.llm_client import (
    generate_text,
    OllamaClientError
)


MAX_QUESTION_LENGTH = 1000


class SQLGenerationError(Exception):
    pass


def process_sql_response(response: str) -> str:

    sql = response.strip()

    # Remove Markdown fences if the model includes them
    if sql.startswith("```"):

        match = re.fullmatch(
            r"```(?:sql)?[ \t]*\r?\n(.*?)\r?\n?```",
            sql,
            flags=re.IGNORECASE | re.DOTALL
        )

        if match is None:
            raise SQLGenerationError(
                "Invalid SQL response format."
            )

        sql = match.group(1).strip()

    # Handle questions outside the available schema
    if sql.upper() == "CANNOT_ANSWER":

        raise SQLGenerationError(
            "The question cannot be answered using "
            "the available database schema."
        )

    if not sql:
        raise SQLGenerationError(
            "The model returned an empty SQL query."
        )

    # Preliminary response format check
    if not re.match(
        r"^(SELECT|WITH)\b",
        sql,
        flags=re.IGNORECASE
    ):

        raise SQLGenerationError(
            "The model did not return a SELECT query candidate."
        )

    return sql


def generate_sql(
    question: str,
    database_path: Path = DATABASE_PATH
) -> str:

    question = question.strip()

    if not question:

        raise ValueError(
            "Question cannot be empty."
        )

    if len(question) > MAX_QUESTION_LENGTH:

        raise ValueError(
            f"Question must not exceed "
            f"{MAX_QUESTION_LENGTH} characters."
        )

    # Retrieve the actual database schema
    schema = get_database_schema(database_path)

    # Construct schema-aware system instructions
    system_prompt = build_system_prompt(schema)

    # Send the question to the local LLM
    response = generate_text(
        prompt=question,
        system_prompt=system_prompt
    )

    # Extract the SQL candidate
    return process_sql_response(response)


if __name__ == "__main__":

    try:

        question = input("Enter your question: ")

        sql = generate_sql(question)

        print("\nGenerated SQL candidate:\n")
        print(sql)

        print("\nNote: SQL has not been validated or executed.")

    except (
        ValueError,
        SQLGenerationError,
        OllamaClientError,
        FileNotFoundError
    ) as exc:

        raise SystemExit(str(exc))