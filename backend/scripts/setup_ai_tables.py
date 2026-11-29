"""Create Gold AI tables and grants using ACCOUNTADMIN. FastAPI still uses OLIST_APP_RO."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.db import connect  # noqa: E402

STATEMENTS = [
    "USE DATABASE OLIST_DB",
    "USE WAREHOUSE COMPUTE_WH",
    """
    CREATE TABLE IF NOT EXISTS GOLD.ASSISTANT_QUERY_CACHE (
        query_hash VARCHAR(64) PRIMARY KEY,
        question VARCHAR(4000),
        sql_text VARCHAR(16000),
        answer VARCHAR(16000),
        rows_json VARCHAR(16777216),
        created_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS GOLD.REVIEW_INTELLIGENCE (
        review_id VARCHAR(64),
        order_id VARCHAR(64),
        review_score NUMBER(2, 0),
        review_comment_message VARCHAR(8000),
        sentiment VARCHAR(16),
        sentiment_confidence FLOAT,
        model_name VARCHAR(256),
        model_version VARCHAR(64),
        processed_at TIMESTAMP_NTZ,
        processing_ms NUMBER(12, 0)
    )
    """,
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
    """,
    "GRANT SELECT, INSERT ON TABLE GOLD.ASSISTANT_QUERY_CACHE TO ROLE OLIST_APP_RO",
    "GRANT SELECT ON TABLE GOLD.REVIEW_INTELLIGENCE TO ROLE OLIST_APP_RO",
    "GRANT SELECT ON TABLE GOLD.REVIEW_THEMES TO ROLE OLIST_APP_RO",
    "GRANT SELECT ON FUTURE TABLES IN SCHEMA GOLD TO ROLE OLIST_APP_RO",
]


def main() -> None:
    connection = connect(role="ACCOUNTADMIN")
    try:
        cursor = connection.cursor()
        for statement in STATEMENTS:
            cursor.execute(statement)
        connection.commit()
    finally:
        connection.close()
    print("Created GOLD.ASSISTANT_QUERY_CACHE, REVIEW_INTELLIGENCE, REVIEW_THEMES")
    print("Granted SELECT/INSERT cache and SELECT reviews/themes to OLIST_APP_RO")


if __name__ == "__main__":
    main()
