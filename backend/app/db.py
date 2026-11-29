from __future__ import annotations

import json
import time
from datetime import date, datetime
from decimal import Decimal
from typing import Any

import snowflake.connector

from app.config import settings
from app.queries import sql_for

_cache: dict[str, tuple[float, list[dict[str, Any]]]] = {}


def _cell(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    return value


def _row(raw: dict[str, Any]) -> dict[str, Any]:
    return {str(key).lower(): _cell(value) for key, value in raw.items()}


def connect(role: str | None = None):
    return snowflake.connector.connect(
        account=settings.snowflake_account,
        user=settings.snowflake_user,
        password=settings.snowflake_password,
        role=role or settings.snowflake_role,
        warehouse=settings.snowflake_warehouse,
        database=settings.snowflake_database,
        schema=settings.snowflake_schema,
        client_session_keep_alive=False,
    )


def fetch(name: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    params = params or {}
    cache_key = f"{name}:{sorted(params.items())}"
    ttl = settings.query_cache_seconds
    now = time.time()
    if ttl > 0 and cache_key in _cache:
        expires, rows = _cache[cache_key]
        if now < expires:
            return rows

    sql = sql_for(name)
    connection = connect()
    try:
        cursor = connection.cursor(snowflake.connector.DictCursor)
        cursor.execute(sql, params)
        rows = [_row(item) for item in cursor.fetchall()]
    finally:
        connection.close()

    if ttl > 0:
        _cache[cache_key] = (now + ttl, rows)
    return rows


def fetch_one(name: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    rows = fetch(name, params)
    return rows[0] if rows else {}


def fetch_sql(sql: str, params: dict[str, Any] | None = None, role: str | None = None) -> list[dict[str, Any]]:
    connection = connect(role=role)
    try:
        cursor = connection.cursor(snowflake.connector.DictCursor)
        cursor.execute(sql, params or {})
        return [_row(item) for item in cursor.fetchall()]
    finally:
        connection.close()


def execute_sql(sql: str, params: dict[str, Any] | None = None, role: str | None = None) -> None:
    connection = connect(role=role)
    try:
        cursor = connection.cursor()
        cursor.execute(sql, params or {})
        connection.commit()
    finally:
        connection.close()


def rows_to_json(rows: list[dict[str, Any]]) -> str:
    return json.dumps(rows, default=str, ensure_ascii=False)
