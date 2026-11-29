-- One-time AI objects. Run as ACCOUNTADMIN (or via backend/scripts/setup_ai_tables.py).
-- FastAPI still uses OLIST_APP_RO: SELECT on Gold, INSERT only on the assistant cache.

USE ROLE ACCOUNTADMIN;
USE DATABASE OLIST_DB;
USE SCHEMA GOLD;
USE WAREHOUSE COMPUTE_WH;

CREATE TABLE IF NOT EXISTS GOLD.ASSISTANT_QUERY_CACHE (
    query_hash VARCHAR(64) PRIMARY KEY,
    question VARCHAR(4000),
    sql_text VARCHAR(16000),
    answer VARCHAR(16000),
    rows_json VARCHAR(16777216),
    created_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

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
);

CREATE TABLE IF NOT EXISTS GOLD.REVIEW_THEMES (
    review_id VARCHAR(64),
    order_id VARCHAR(64),
    review_score NUMBER(2, 0),
    theme VARCHAR(32),
    matched_term VARCHAR(64),
    review_comment_message VARCHAR(8000),
    method VARCHAR(32),
    processed_at TIMESTAMP_NTZ
);

GRANT SELECT, INSERT ON TABLE GOLD.ASSISTANT_QUERY_CACHE TO ROLE OLIST_APP_RO;
GRANT SELECT ON TABLE GOLD.REVIEW_INTELLIGENCE TO ROLE OLIST_APP_RO;
GRANT SELECT ON TABLE GOLD.REVIEW_THEMES TO ROLE OLIST_APP_RO;
GRANT SELECT ON FUTURE TABLES IN SCHEMA GOLD TO ROLE OLIST_APP_RO;
