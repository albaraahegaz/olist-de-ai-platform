"""Reject anything that is not a single read-only SELECT on GOLD tables."""

from __future__ import annotations

import re

MAX_ROWS = 200

ALLOWED_TABLES = {
    "MART_OVERVIEW",
    "MART_SALES_MONTHLY",
    "MART_SALES_BY_STATE",
    "MART_SALES_BY_CATEGORY",
    "MART_DELIVERY_SLA",
    "MART_REVIEWS",
    "MART_PAYMENT_MIX",
    "MART_REVIEW_INTELLIGENCE",
    "MART_REVIEW_THEMES",
    "FCT_ORDERS",
    "FCT_ORDER_ITEMS",
    "DIM_CUSTOMERS",
    "DIM_PRODUCTS",
    "REVIEW_INTELLIGENCE",
    "REVIEW_THEMES",
}

FORBIDDEN = (
    "INSERT",
    "UPDATE",
    "DELETE",
    "MERGE",
    "DROP",
    "ALTER",
    "CREATE",
    "TRUNCATE",
    "GRANT",
    "REVOKE",
    "COPY",
    "PUT",
    "GET",
    "CALL",
    "EXECUTE",
    "UNDROP",
    "TASK",
    "STREAM",
    "PROCEDURE",
    "FUNCTION",
    "STAGE",
    "PIPE",
    "WAREHOUSE",
    "ACCOUNT",
    "INTO",
    "REMOVE",
    "LIST",
)

_FROM_JOIN = re.compile(r"\b(?:FROM|JOIN)\s+([A-Z0-9_\.\"`]+)", re.IGNORECASE)
_LIMIT = re.compile(r"\bLIMIT\s+\d+\b", re.IGNORECASE)


class SqlGuardError(ValueError):
    pass


def _strip_comments(sql: str) -> str:
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
    sql = re.sub(r"--[^\n]*", " ", sql)
    return sql


def _normalize(sql: str) -> str:
    cleaned = _strip_comments(sql).strip().rstrip(";")
    cleaned = cleaned.replace("`", "").replace('"', "")
    return re.sub(r"\s+", " ", cleaned).strip()


def _cte_names(sql: str) -> set[str]:
    if not re.match(r"^WITH\b", sql, re.IGNORECASE):
        return set()
    return {match.group(1).upper() for match in re.finditer(r"\b([A-Z0-9_]+)\s+AS\s*\(", sql, re.IGNORECASE)}


def _table_name(raw: str) -> str:
    token = raw.replace('"', "").replace("`", "").upper()
    parts = [part for part in token.split(".") if part]
    return parts[-1]


def validate_select(sql: str) -> str:
    if not sql or not sql.strip():
        raise SqlGuardError("Empty SQL")
    normalized = _normalize(sql)
    if ";" in normalized:
        raise SqlGuardError("Multiple statements are not allowed")
    head = normalized.upper()
    if not (head.startswith("SELECT") or head.startswith("WITH")):
        raise SqlGuardError("Only SELECT / WITH queries are allowed")
    compact = f" {head} "
    for word in FORBIDDEN:
        if f" {word} " in compact:
            raise SqlGuardError(f"Forbidden keyword: {word}")

    ctes = _cte_names(normalized)
    referenced = {_table_name(match.group(1)) for match in _FROM_JOIN.finditer(normalized)}
    unknown = referenced - ALLOWED_TABLES - ctes
    if unknown:
        raise SqlGuardError(
            "Only GOLD analytics tables are allowed. Blocked: " + ", ".join(sorted(unknown))
        )
    if not (referenced & ALLOWED_TABLES) and not ctes:
        raise SqlGuardError("Query does not reference a GOLD table")

    if not _LIMIT.search(normalized):
        normalized = f"{normalized} LIMIT {MAX_ROWS}"
    else:
        normalized = re.sub(
            r"\bLIMIT\s+(\d+)\b",
            lambda match: f"LIMIT {min(int(match.group(1)), MAX_ROWS)}",
            normalized,
            flags=re.IGNORECASE,
        )
    return normalized


GOLD_SCHEMA_PROMPT = """
You write Snowflake SQL for OLIST_DB.GOLD. Rules:
- One statement only. SELECT or WITH ... SELECT.
- Always qualify tables as GOLD.<TABLE>.
- Never INSERT/UPDATE/DELETE/DROP/ALTER/CREATE/GRANT/COPY.
- Prefer marts for KPIs. Use facts/dims only when needed.
- Add LIMIT 50 unless the user asks for a longer list (max 200).
- Currency is BRL. Dates are 2016-2018 Brazilian e-commerce.

Tables:
- GOLD.MART_OVERVIEW(orders, customers, gmv, avg_review_score) — already one KPI row. SELECT the columns; do not COUNT(*) or SUM() this table.
- GOLD.MART_SALES_MONTHLY(month, orders, customers, gmv, payment_value)
- GOLD.MART_SALES_BY_STATE(customer_state, customers, orders, gmv)
- GOLD.MART_SALES_BY_CATEGORY(category, orders, gmv)
- GOLD.MART_DELIVERY_SLA(delivery_status, orders, avg_actual_vs_estimated_days)
- GOLD.MART_REVIEWS(review_score, reviews, with_comment)
- GOLD.MART_PAYMENT_MIX(payment_type, payments)
- GOLD.FCT_ORDERS(order_id, customer_id, order_status, order_purchase_timestamp, gmv, freight, payment_value, review_score, delivery_status, is_sla_eligible, items_count)
- GOLD.FCT_ORDER_ITEMS(order_id, order_item_id, product_id, price, freight_value)
- GOLD.DIM_CUSTOMERS(customer_id, customer_unique_id, customer_city, customer_state, customer_zip_code_prefix)
- GOLD.DIM_PRODUCTS(product_id, product_category_name, product_category_name_english, category_translation_status)
- GOLD.REVIEW_INTELLIGENCE(review_id, order_id, review_score, review_comment_message, sentiment, sentiment_confidence, model_name, model_version, processed_at)
- GOLD.MART_REVIEW_INTELLIGENCE(sentiment, reviews, avg_confidence) — may be missing before dbt run
- GOLD.REVIEW_THEMES(review_id, order_id, review_score, theme, matched_term, method, processed_at) — keyword themes; a comment may have several rows
- GOLD.MART_REVIEW_THEMES(theme, mentions, reviews) — may be missing before dbt run

Return ONLY the SQL. No markdown fences, no explanation.
""".strip()
