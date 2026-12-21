"""Resolve named database environments from the local .env and build engines.

Connection strings are read only from environment variables (loaded from a
gitignored .env). Each variable named CONN_<NAME> defines one environment; the
<NAME> part, lower cased, is what the user passes to --baseline / --modified.
Connection strings are never printed.
"""

from __future__ import annotations

import os
from urllib.parse import quote_plus

import pyodbc
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

PREFIX = "CONN_"


class InvalidOdbcDriverError(ValueError):
    """Raised when an ODBC connection does not name an installed driver."""


def load_environments() -> dict[str, str]:
    """Return a map of environment name (lower case) to connection string."""
    load_dotenv()
    environments: dict[str, str] = {}
    for key, value in os.environ.items():
        if key.startswith(PREFIX) and value and value.strip():
            environments[key[len(PREFIX) :].lower()] = value.strip()
    return environments


def build_engine(conn_str: str) -> Engine:
    """Build a SQLAlchemy engine from an ODBC connection string or a full URL."""
    if "://" in conn_str:
        url = conn_str
    else:
        driver_fields = [
            part.split("=", 1)[1].strip().strip('"').strip("{}").strip()
            for part in conn_str.split(";")
            if "=" in part and part.split("=", 1)[0].strip().casefold() == "driver"
        ]
        installed_drivers = {driver.casefold() for driver in pyodbc.drivers()}
        if (
            len(driver_fields) != 1
            or driver_fields[0].casefold() not in installed_drivers
        ):
            available = ", ".join(sorted(pyodbc.drivers())) or "none detected"
            raise InvalidOdbcDriverError(
                "Each CONN_<NAME> value in .env must start with exactly one "
                "installed driver field, for example "
                "DRIVER={ODBC Driver 17 for SQL Server};Server=tcp:<host>,1433;... "
                f"Installed ODBC drivers: {available}."
            )
        url = "mssql+pyodbc:///?odbc_connect=" + quote_plus(conn_str)
    return create_engine(url)
