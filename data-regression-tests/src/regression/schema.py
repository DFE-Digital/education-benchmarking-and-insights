"""SQL Server introspection helpers: tables, columns, and primary keys."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import text
from sqlalchemy.engine import Engine


@dataclass(frozen=True)
class TableName:
    schema: str
    name: str

    @classmethod
    def parse(cls, raw: str, default_schema: str = "dbo") -> "TableName":
        cleaned = raw.strip().strip("[]")
        if "." in cleaned:
            schema, _, name = cleaned.partition(".")
            return cls(schema.strip().strip("[]"), name.strip().strip("[]"))
        return cls(default_schema, cleaned)

    @property
    def key(self) -> str:
        """Lower cased schema.table, used for case insensitive matching."""
        return f"{self.schema.lower()}.{self.name.lower()}"

    @property
    def qualified(self) -> str:
        return f"[{self.schema}].[{self.name}]"

    def __str__(self) -> str:
        return f"{self.schema}.{self.name}"


def list_base_tables(engine: Engine) -> list[TableName]:
    query = text(
        "SELECT TABLE_SCHEMA, TABLE_NAME FROM INFORMATION_SCHEMA.TABLES "
        "WHERE TABLE_TYPE = 'BASE TABLE' ORDER BY TABLE_SCHEMA, TABLE_NAME"
    )
    with engine.connect() as conn:
        return [TableName(row[0], row[1]) for row in conn.execute(query)]


def get_columns(engine: Engine, table: TableName) -> list[str]:
    query = text(
        "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS "
        "WHERE TABLE_SCHEMA = :s AND TABLE_NAME = :t ORDER BY ORDINAL_POSITION"
    )
    with engine.connect() as conn:
        return [row[0] for row in conn.execute(query, {"s": table.schema, "t": table.name})]


def get_primary_key(engine: Engine, table: TableName) -> list[str]:
    query = text(
        "SELECT kcu.COLUMN_NAME "
        "FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS tc "
        "JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu "
        "  ON tc.CONSTRAINT_NAME = kcu.CONSTRAINT_NAME "
        " AND tc.TABLE_SCHEMA = kcu.TABLE_SCHEMA "
        " AND tc.TABLE_NAME = kcu.TABLE_NAME "
        "WHERE tc.CONSTRAINT_TYPE = 'PRIMARY KEY' "
        "  AND tc.TABLE_SCHEMA = :s AND tc.TABLE_NAME = :t "
        "ORDER BY kcu.ORDINAL_POSITION"
    )
    with engine.connect() as conn:
        return [row[0] for row in conn.execute(query, {"s": table.schema, "t": table.name})]
