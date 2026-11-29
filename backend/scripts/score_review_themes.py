"""Tag Olist review comments with keyword themes and load GOLD.REVIEW_THEMES.

Does not call Hugging Face. Sentiment stays in GOLD.REVIEW_INTELLIGENCE.
Uses ACCOUNTADMIN to write; FastAPI still reads with OLIST_APP_RO.
"""

from __future__ import annotations

import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.db import connect  # noqa: E402
from app.themes import extract_themes  # noqa: E402

METHOD = "keyword-v1"


def _fetch_comments(limit: int | None = None) -> list[dict]:
    limit_sql = f" LIMIT {int(limit)}" if limit else ""
    candidates = [
        """
        SELECT review_id, order_id, review_score, review_comment_message
        FROM STG.STG_REVIEWS
        WHERE review_comment_message IS NOT NULL
          AND LENGTH(TRIM(review_comment_message)) >= 8
        """,
        """
        SELECT "review_id" AS review_id, "order_id" AS order_id,
               "review_score" AS review_score, "review_comment_message" AS review_comment_message
        FROM STAGING.REVIEWS
        WHERE "review_comment_message" IS NOT NULL
          AND LENGTH(TRIM("review_comment_message")) >= 8
        """,
        """
        SELECT review_id, order_id, review_score, review_comment_message
        FROM GOLD.REVIEW_INTELLIGENCE
        WHERE review_comment_message IS NOT NULL
          AND LENGTH(TRIM(review_comment_message)) >= 8
        """,
    ]
    connection = connect(role="ACCOUNTADMIN")
    try:
        cursor = connection.cursor()
        last_error: Exception | None = None
        for sql in candidates:
            try:
                cursor.execute(sql + limit_sql)
                columns = [col[0].lower() for col in cursor.description]
                return [dict(zip(columns, row)) for row in cursor.fetchall()]
            except Exception as exc:  # noqa: BLE001
                last_error = exc
        raise RuntimeError(f"Could not read review comments: {last_error}") from last_error
    finally:
        connection.close()


def load_themes(rows: list[dict]) -> int:
    connection = connect(role="ACCOUNTADMIN")
    cursor = connection.cursor()
    cursor.execute("USE DATABASE OLIST_DB")
    cursor.execute("USE WAREHOUSE COMPUTE_WH")
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS GOLD.REVIEW_THEMES (
            review_id VARCHAR(64),
            order_id VARCHAR(64),
            review_score NUMBER(2, 0),
            theme VARCHAR(32),
            matched_term VARCHAR(64),
            review_comment_message VARCHAR(8000),
            method VARCHAR(32),
            processed_at TIMESTAMP_NTZ
        )
        """
    )
    cursor.execute("TRUNCATE TABLE GOLD.REVIEW_THEMES")
    insert_sql = """
        INSERT INTO GOLD.REVIEW_THEMES (
            review_id, order_id, review_score, theme, matched_term,
            review_comment_message, method, processed_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    processed_at = datetime.now(timezone.utc).replace(tzinfo=None)
    payload: list[tuple] = []
    tagged = 0
    for row in rows:
        text = (row.get("review_comment_message") or "").strip()[:4000]
        matches = extract_themes(text)
        if not matches:
            continue
        tagged += 1
        for theme, term in matches:
            payload.append(
                (
                    str(row.get("review_id")),
                    str(row.get("order_id")),
                    int(row.get("review_score") or 0),
                    theme,
                    term[:64],
                    text,
                    METHOD,
                    processed_at,
                )
            )
    step = 500
    for index in range(0, len(payload), step):
        cursor.executemany(insert_sql, payload[index : index + step])
        connection.commit()
        print(f"Inserted {min(index + step, len(payload))}/{len(payload)} theme rows")
    cursor.execute("GRANT SELECT ON TABLE GOLD.REVIEW_THEMES TO ROLE OLIST_APP_RO")
    connection.commit()
    connection.close()
    return tagged


def main() -> None:
    limit_env = os.environ.get("THEME_SCORE_ROWS")
    fetch_limit = int(limit_env) if limit_env else None
    print("Fetching review comments ...")
    started = time.perf_counter()
    rows = _fetch_comments(limit=fetch_limit)
    print(f"Loaded {len(rows)} comments")
    tagged = load_themes(rows)
    print(f"Done. Tagged {tagged} comments into GOLD.REVIEW_THEMES in {time.perf_counter() - started:.1f}s")


if __name__ == "__main__":
    main()
