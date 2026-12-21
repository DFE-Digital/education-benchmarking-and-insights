"""Resolve named database environments from the local .env and build engines.

Connection strings are read only from environment variables (loaded from a
gitignored .env). Each variable named CONN_<NAME> defines one environment; the
<NAME> part, lower cased, is what the user passes to --baseline / --modified.
Connection strings are never printed.
"""

from __future__ import annotations

import os
from urllib.parse import quote_plus

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

PREFIX = "CONN_"


def load_environments() -> dict[str, str]:
    """Return a map of environment name (lower case) to connection string."""
    load_dotenv()
    environments: dict[str, str] = {}
    for key, value in os.environ.items():
        if key.startswith(PREFIX) and value and value.strip():
            environments[key[len(PREFIX):].lower()] = value.strip()
    return environments


def build_engine(conn_str: str) -> Engine:
    """Build a SQLAlchemy engine from an ODBC connection string or a full URL."""
    if "://" in conn_str:
        url = conn_str
    else:
        url = "mssql+pyodbc:///?odbc_connect=" + quote_plus(conn_str)
    return create_engine(url)
