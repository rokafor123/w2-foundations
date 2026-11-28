"""Database connection helpers for the Vulnerability Management Tracker."""

import os
from datetime import datetime
from typing import Any

from dotenv import load_dotenv
import psycopg
from psycopg.rows import dict_row

# Load variables from a local .env file if present (never committed to Git).
load_dotenv()


CONNECT_TIMEOUT_SECONDS = 5


def get_db_connection() -> psycopg.Connection[dict[str, Any]]:
    """Open and return a PostgreSQL connection configured via environment variables."""
    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        return psycopg.connect(
            database_url,
            connect_timeout=CONNECT_TIMEOUT_SECONDS,
            row_factory=dict_row,
        )

    dbname = os.environ.get("PGDATABASE")
    user = os.environ.get("PGUSER")
    if not dbname or not user:
        raise RuntimeError(
            "Database configuration missing. Set DATABASE_URL or PGDATABASE and PGUSER "
            "in your environment or .env file."
        )

    conn_kwargs: dict[str, Any] = {
        "host": os.environ.get("PGHOST", "localhost"),
        "port": os.environ.get("PGPORT", "5432"),
        "dbname": dbname,
        "user": user,
        "connect_timeout": CONNECT_TIMEOUT_SECONDS,
        "row_factory": dict_row,
    }
    password = os.environ.get("PGPASSWORD")
    if password:
        conn_kwargs["password"] = password

    return psycopg.connect(**conn_kwargs)


def check_db_connection() -> None:
    """Run a lightweight query to verify PostgreSQL connectivity."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
            cur.fetchone()
    finally:
        conn.close()


def serialize_row(row: dict[str, Any]) -> dict[str, Any]:
    """Convert database row values (such as datetimes) into JSON-safe types."""
    serialized: dict[str, Any] = {}
    for key, value in row.items():
        if isinstance(value, datetime):
            serialized[key] = value.isoformat()
        else:
            serialized[key] = value
    return serialized
