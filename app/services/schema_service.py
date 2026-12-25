import sqlite3

from contextlib import closing
from pathlib import Path

from app.core.config import DATABASE_PATH

from app.schemas.database_schema import (
    ColumnSchema,
    ForeignKeySchema,
    TableSchema,
    DatabaseSchema
)


ALLOWED_TABLES = (
    "customers",
    "products",
    "orders",
    "order_items"
)


BUSINESS_RULES = [
    "All monetary values are stored in paise.",
    "Divide paise by 100 to obtain rupees.",
    "Revenue only includes orders with COMPLETED status.",
    "Calculate historical revenue using order_items.unit_price_paise.",
    "Order statuses are PENDING, COMPLETED and CANCELLED.",
    "Dates are stored in YYYY-MM-DD format."
]


def get_database_schema(
    database_path: Path = DATABASE_PATH
) -> DatabaseSchema:

    if not database_path.is_file():
        raise FileNotFoundError(
            "Database not found. Initialize it first."
        )

    # Open database in read-only mode
    database_uri = database_path.resolve().as_uri() + "?mode=ro"

    tables = []

    with closing(
        sqlite3.connect(database_uri, uri=True)
    ) as connection:

        connection.row_factory = sqlite3.Row

        connection.execute("PRAGMA query_only = ON")

        # Discover approved tables
        placeholders = ", ".join(
            ["?"] * len(ALLOWED_TABLES)
        )

        table_rows = connection.execute(
            f"""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name IN ({placeholders})
            ORDER BY name
            """,
            ALLOWED_TABLES
        ).fetchall()

        discovered_tables = {
            row["name"] for row in table_rows
        }

        if discovered_tables != set(ALLOWED_TABLES):
            raise RuntimeError(
                "One or more required database tables are missing."
            )

        for table_row in table_rows:

            table_name = table_row["name"]

            # Discover columns
            column_rows = connection.execute(
                """
                SELECT
                    name,
                    type,
                    "notnull" AS declared_not_null,
                    pk
                FROM pragma_table_info(?)
                ORDER BY cid
                """,
                (table_name,)
            ).fetchall()

            columns = []

            for row in column_rows:

                columns.append(
                    ColumnSchema(
                        name=row["name"],
                        data_type=row["type"],
                        declared_not_null=bool(
                            row["declared_not_null"]
                        ),
                        primary_key_position=row["pk"]
                    )
                )

            # Discover foreign keys
            foreign_key_rows = connection.execute(
                """
                SELECT
                    "from" AS column_name,
                    "table" AS referenced_table,
                    "to" AS referenced_column
                FROM pragma_foreign_key_list(?)
                ORDER BY id, seq
                """,
                (table_name,)
            ).fetchall()

            foreign_keys = []

            for row in foreign_key_rows:

                if row["referenced_table"] not in ALLOWED_TABLES:
                    raise RuntimeError(
                        "Foreign key references an unauthorized table."
                    )

                foreign_keys.append(
                    ForeignKeySchema(
                        column_name=row["column_name"],
                        referenced_table=row["referenced_table"],
                        referenced_column=row["referenced_column"]
                    )
                )

            tables.append(
                TableSchema(
                    name=table_name,
                    columns=columns,
                    foreign_keys=foreign_keys
                )
            )

    return DatabaseSchema(
        tables=tables,
        business_rules=BUSINESS_RULES
    )


if __name__ == "__main__":

    schema = get_database_schema()

    print(schema.model_dump_json(indent=2))