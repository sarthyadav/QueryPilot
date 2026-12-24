import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.core.config import DATABASE_PATH


@contextmanager
def get_connection(
    database_path: Path = DATABASE_PATH
) -> Iterator[sqlite3.Connection]:

    # Create the database directory if it does not exist
    database_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Establish a database connection
    connection = sqlite3.connect(database_path)

    try:
        # Allow access to columns by their names
        connection.row_factory = sqlite3.Row

        # Enable foreign key enforcement
        connection.execute("PRAGMA foreign_keys = ON")

        # Manage transaction commit and rollback
        with connection:
            yield connection

    finally:
        # Always close the connection
        connection.close()