"""MySQL database connection and transaction helpers."""

from contextlib import contextmanager
from typing import Any

import mysql.connector
from flask import current_app, g


def get_db():
    """Return a per-request MySQL connection stored in Flask's `g` object."""
    if "db" not in g:
        g.db = mysql.connector.connect(
            host=current_app.config["DB_HOST"],
            port=current_app.config["DB_PORT"],
            database=current_app.config["DB_NAME"],
            user=current_app.config["DB_USER"],
            password=current_app.config["DB_PASSWORD"],
            charset="utf8mb4",
            collation="utf8mb4_unicode_ci",
            autocommit=True,
            use_pure=True,
        )
    return g.db


def close_db(exception: BaseException | None = None) -> None:
    """Close the active request database connection on teardown."""
    db = g.pop("db", None)
    if db is not None:
        try:
            db.close()
        except Exception:
            current_app.logger.exception("Failed to close database connection cleanly.")


def query_all(sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    """Execute a parameterized SELECT query and return all rows as dicts."""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(sql, params)
        return cursor.fetchall()
    finally:
        cursor.close()


def query_one(sql: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
    """Execute a parameterized SELECT query and return a single dict row or None."""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(sql, params)
        return cursor.fetchone()
    finally:
        cursor.close()


def execute_write(sql: str, params: tuple[Any, ...] = ()) -> tuple[int, int]:
    """Execute a parameterized INSERT/UPDATE/DELETE statement and return (lastrowid, rowcount)."""
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(sql, params)
        return cursor.lastrowid, cursor.rowcount
    finally:
        cursor.close()


@contextmanager
def db_transaction():
    """Context manager yielding a dict cursor wrapped in an explicit MySQL transaction."""
    conn = get_db()
    previous_autocommit = conn.autocommit
    conn.autocommit = False
    conn.start_transaction()
    cursor = conn.cursor(dictionary=True)
    try:
        yield cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.autocommit = previous_autocommit

