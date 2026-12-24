from pathlib import Path

from app.core.config import DATABASE_PATH
from app.database.connection import get_connection


# Locate schema.sql in the current module's directory
SCHEMA_PATH = Path(__file__).resolve().with_name("schema.sql")


def initialize_database(
    database_path: Path = DATABASE_PATH
) -> None:

    # Read SQL statements from the schema file
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")

    # Execute all schema statements within a transaction
    with get_connection(database_path) as connection:
        connection.executescript(
            "BEGIN;\n" + schema_sql + "\nCOMMIT;"
        )


if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully.")