from __future__ import annotations

import hashlib
import json
import re
from typing import Any

import httpx

from app.config import settings
from app.db import execute_sql, fetch_sql, rows_to_json
from app.sql_guard import GOLD_SCHEMA_PROMPT, SqlGuardError, validate_select

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


def _hash_question(question: str) -> str:
    normalized = re.sub(r"\s+", " ", question.strip().lower())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _chat(messages: list[dict[str, str]], max_tokens: int = 700) -> str:
    if not settings.groq_api_key:
        raise RuntimeError("GROQ_API_KEY is missing")
    response = httpx.post(
        GROQ_URL,
        headers={
            "Authorization": f"Bearer {settings.groq_api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": settings.groq_model,
            "temperature": 0,
            "max_tokens": max_tokens,
            "messages": messages,
        },
        timeout=60.0,
    )
    response.raise_for_status()
    payload = response.json()
    return str(payload["choices"][0]["message"]["content"]).strip()


def _extract_sql(text: str) -> str:
    fenced = re.search(r"```(?:sql)?\s*(.*?)```", text, re.IGNORECASE | re.DOTALL)
    if fenced:
        return fenced.group(1).strip()
    return text.strip()


def _load_cache(query_hash: str) -> dict[str, Any] | None:
    rows = fetch_sql(
        """
        SELECT question, sql_text, answer, rows_json
        FROM GOLD.ASSISTANT_QUERY_CACHE
        WHERE query_hash = %(query_hash)s
        """,
        {"query_hash": query_hash},
    )
    if not rows:
        return None
    row = rows[0]
    try:
        table = json.loads(row.get("rows_json") or "[]")
    except json.JSONDecodeError:
        table = []
    return {
        "question": row.get("question"),
        "sql": row.get("sql_text"),
        "answer": row.get("answer"),
        "rows": table,
        "cached": True,
        "model": settings.groq_model,
    }


def _save_cache(query_hash: str, question: str, sql: str, answer: str, rows: list[dict[str, Any]]) -> None:
    execute_sql(
        """
        INSERT INTO GOLD.ASSISTANT_QUERY_CACHE
            (query_hash, question, sql_text, answer, rows_json)
        SELECT
            %(query_hash)s, %(question)s, %(sql_text)s, %(answer)s, %(rows_json)s
        WHERE NOT EXISTS (
            SELECT 1 FROM GOLD.ASSISTANT_QUERY_CACHE
            WHERE query_hash = %(query_hash)s
        )
        """,
        {
            "query_hash": query_hash,
            "question": question[:4000],
            "sql_text": sql[:16000],
            "answer": answer[:16000],
            "rows_json": rows_to_json(rows)[:1_000_000],
        },
    )


def ask(question: str) -> dict[str, Any]:
    cleaned = question.strip()
    if len(cleaned) < 3:
        raise ValueError("Ask a longer business question")
    query_hash = _hash_question(cleaned)
    cached = _load_cache(query_hash)
    if cached:
        return cached

    raw_sql = _extract_sql(
        _chat(
            [
                {"role": "system", "content": GOLD_SCHEMA_PROMPT},
                {"role": "user", "content": cleaned},
            ],
            max_tokens=500,
        )
    )
    try:
        sql = validate_select(raw_sql)
    except SqlGuardError as exc:
        raise ValueError(f"The generated SQL was blocked: {exc}") from exc

    rows = fetch_sql(sql)
    preview = json.dumps(rows[:25], default=str, ensure_ascii=False)
    answer = _chat(
        [
            {
                "role": "system",
                "content": (
                    "You are an analytics assistant for Olist Brazilian e-commerce. "
                    "Answer the stakeholder in clear English using only the SQL result. "
                    "Mention units (orders, BRL) when relevant. Do not invent numbers."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Question: {cleaned}\n\nSQL:\n{sql}\n\nResult JSON:\n{preview}"
                ),
            },
        ],
        max_tokens=700,
    )
    try:
        _save_cache(query_hash, cleaned, sql, answer, rows)
    except Exception:
        # Cache is an acceleration, not a requirement for a correct answer.
        pass
    return {
        "question": cleaned,
        "sql": sql,
        "answer": answer,
        "rows": rows,
        "cached": False,
        "model": settings.groq_model,
    }
