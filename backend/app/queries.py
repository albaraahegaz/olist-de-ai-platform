"""Approved, parameterized, read-only SQL. FastAPI never executes client SQL."""

QUERIES: dict[str, str] = {
    "overview": """
        SELECT orders, customers, gmv, avg_review_score
        FROM GOLD.mart_overview
    """,
    "monthly": """
        SELECT TO_CHAR(month, 'YYYY-MM') AS month, gmv AS revenue, orders
        FROM GOLD.mart_sales_monthly
        ORDER BY month
    """,
    "order_status": """
        SELECT order_status AS status, COUNT(*) AS orders
        FROM GOLD.fct_orders
        GROUP BY order_status
        ORDER BY orders DESC
    """,
    "payment_mix": """
        SELECT payment_type AS label, payments AS value
        FROM GOLD.mart_payment_mix
        ORDER BY value DESC
    """,
    "top_categories": """
        SELECT category, orders, gmv AS revenue,
               IFF(orders = 0, 0, gmv / orders) AS average_ticket
        FROM GOLD.mart_sales_by_category
        ORDER BY revenue DESC
        LIMIT %(limit)s
    """,
    "top_states": """
        SELECT customer_state AS state, customers, orders, gmv AS revenue
        FROM GOLD.mart_sales_by_state
        ORDER BY revenue DESC
        LIMIT %(limit)s
    """,
    "period": """
        SELECT
            TO_CHAR(MIN(order_purchase_timestamp), 'YYYY-MM-DD') AS period_start,
            TO_CHAR(MAX(order_purchase_timestamp), 'YYYY-MM-DD') AS period_end
        FROM GOLD.fct_orders
    """,
    "unique_customers": """
        SELECT COUNT(DISTINCT c.customer_unique_id) AS unique_customers
        FROM GOLD.fct_orders o
        JOIN GOLD.dim_customers c ON o.customer_id = c.customer_id
    """,
    "delivery_sla": """
        SELECT delivery_status, orders, avg_actual_vs_estimated_days
        FROM GOLD.mart_delivery_sla
    """,
    "top_orders": """
        SELECT order_id, TO_CHAR(order_purchase_timestamp, 'YYYY-MM-DD') AS purchased_at,
               order_status AS status, items_count AS items, gmv
        FROM GOLD.fct_orders
        ORDER BY gmv DESC
        LIMIT %(limit)s
    """,
    "product_catalog": """
        SELECT
            i.product_id,
            COALESCE(p.product_category_name_english, 'unknown') AS category,
            COUNT(*) AS orders,
            SUM(i.price) AS revenue,
            AVG(o.review_score) AS average_review
        FROM GOLD.fct_order_items i
        JOIN GOLD.dim_products p ON i.product_id = p.product_id
        JOIN GOLD.fct_orders o ON i.order_id = o.order_id
        GROUP BY i.product_id, COALESCE(p.product_category_name_english, 'unknown')
        ORDER BY revenue DESC
        LIMIT %(limit)s
    """,
    "product_kpis": """
        SELECT
            COUNT(DISTINCT product_id) AS products,
            COUNT(DISTINCT COALESCE(product_category_name_english, 'unknown')) AS categories
        FROM GOLD.dim_products
    """,
    "customer_repeat": """
        SELECT
            SUM(IFF(order_count = 1, 1, 0)) AS one_time,
            SUM(IFF(order_count > 1, 1, 0)) AS repeat
        FROM (
            SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS order_count
            FROM GOLD.fct_orders o
            JOIN GOLD.dim_customers c ON o.customer_id = c.customer_id
            GROUP BY c.customer_unique_id
        )
    """,
    "monthly_new_customers": """
        SELECT TO_CHAR(first_order, 'YYYY-MM') AS label, COUNT(*) AS value
        FROM (
            SELECT c.customer_unique_id, MIN(o.order_purchase_timestamp) AS first_order
            FROM GOLD.fct_orders o
            JOIN GOLD.dim_customers c ON o.customer_id = c.customer_id
            GROUP BY c.customer_unique_id
        )
        GROUP BY 1
        ORDER BY 1
    """,
    "recent_customers": """
        SELECT
            c.customer_unique_id,
            c.customer_state AS state,
            COUNT(DISTINCT o.order_id) AS orders,
            SUM(o.gmv) AS lifetime_value,
            TO_CHAR(MAX(o.order_purchase_timestamp), 'YYYY-MM-DD') AS last_order_at
        FROM GOLD.fct_orders o
        JOIN GOLD.dim_customers c ON o.customer_id = c.customer_id
        GROUP BY c.customer_unique_id, c.customer_state
        ORDER BY MAX(o.order_purchase_timestamp) DESC
        LIMIT %(limit)s
    """,
    "review_sentiment_mix": """
        SELECT sentiment, COUNT(*) AS reviews, AVG(sentiment_confidence) AS avg_confidence
        FROM GOLD.review_intelligence
        GROUP BY sentiment
        ORDER BY reviews DESC
    """,
    "review_model_meta": """
        SELECT
            COUNT(*) AS scored_reviews,
            MAX(model_name) AS model_name,
            MAX(model_version) AS model_version,
            MAX(processed_at) AS processed_at
        FROM GOLD.review_intelligence
    """,
    "review_samples": """
        SELECT
            review_id,
            order_id,
            review_score,
            sentiment,
            sentiment_confidence,
            LEFT(review_comment_message, 280) AS comment
        FROM GOLD.review_intelligence
        QUALIFY ROW_NUMBER() OVER (PARTITION BY sentiment ORDER BY sentiment_confidence DESC) <= 4
        ORDER BY sentiment, sentiment_confidence DESC
    """,
    "review_theme_mix": """
        SELECT theme, COUNT(*) AS mentions, COUNT(DISTINCT review_id) AS reviews
        FROM GOLD.review_themes
        GROUP BY theme
        ORDER BY reviews DESC
    """,
    "review_theme_meta": """
        SELECT
            COUNT(DISTINCT review_id) AS tagged_reviews,
            COUNT(*) AS mentions
        FROM GOLD.review_themes
    """,
}

FORBIDDEN_SQL = ("INSERT", "UPDATE", "DELETE", "MERGE", "DROP", "ALTER", "CREATE", "TRUNCATE", "GRANT")


def sql_for(name: str) -> str:
    if name not in QUERIES:
        raise KeyError(f"Unknown query: {name}")
    return QUERIES[name]


def assert_read_only_catalog() -> None:
    for name, sql in QUERIES.items():
        compact = " ".join(sql.upper().split())
        if not compact.lstrip().startswith("SELECT"):
            raise ValueError(f"{name} is not a SELECT")
        for word in FORBIDDEN_SQL:
            if f" {word} " in f" {compact} ":
                raise ValueError(f"{name} contains forbidden keyword {word}")
