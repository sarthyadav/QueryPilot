from pydantic import BaseModel


class ColumnSchema(BaseModel):

    name: str
    data_type: str
    declared_not_null: bool
    primary_key_position: int


class ForeignKeySchema(BaseModel):

    column_name: str
    referenced_table: str
    referenced_column: str | None


class TableSchema(BaseModel):

    name: str
    columns: list[ColumnSchema]
    foreign_keys: list[ForeignKeySchema]


class DatabaseSchema(BaseModel):

    tables: list[TableSchema]
    business_rules: list[str]