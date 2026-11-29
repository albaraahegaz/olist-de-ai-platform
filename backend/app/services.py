from __future__ import annotations

from typing import Any, Callable

from app.themes import THEME_LABELS

Fetch = Callable[..., Any]


def _num(value: Any) -> float:
    if value is None:
        return 0.0
    return float(value)


def _meta(period: dict[str, Any]) -> dict[str, Any]:
    return {
        "source": "gold",
        "dataset": "Olist Brazilian E-Commerce — Snowflake Gold",
        "periodStart": period.get("period_start") or "",
        "periodEnd": period.get("period_end") or "",
        "currency": "BRL",
        "note": "Live aggregates from OLIST_DB.GOLD via FastAPI. The frontend does not query Snowflake.",
    }


def _share(part: float, whole: float) -> float:
    if whole == 0:
        return 0.0
    return part / whole


def build_overview(fetch: Fetch, fetch_one: Fetch) -> dict[str, Any]:
    overview = fetch_one("overview")
    unique = fetch_one("unique_customers")
    period = fetch_one("period")
    monthly = fetch("monthly")
    statuses = fetch("order_status")
    payments = fetch("payment_mix")
    categories = fetch("top_categories", {"limit": 8})
    states = fetch("top_states", {"limit": 8})

    orders = _num(overview.get("orders"))
    gmv = _num(overview.get("gmv"))
    delivered = next((row for row in statuses if str(row.get("status", "")).lower() == "delivered"), {})
    delivered_orders = _num(delivered.get("orders"))
    status_total = sum(_num(row.get("orders")) for row in statuses)
    state_total = sum(_num(row.get("revenue")) for row in states)

    return {
        "meta": _meta(period),
        "kpis": [
            {"id": "gmv", "label": "Gross merchandise value", "value": gmv, "format": "currency", "delta": None, "hint": "Sum of item price in Gold fct_orders.gmv"},
            {"id": "orders", "label": "Orders", "value": orders, "format": "number", "delta": None, "hint": "All order statuses, including canceled"},
            {"id": "aov", "label": "Average order value", "value": (gmv / orders) if orders else 0, "format": "currency", "delta": None, "hint": "GMV divided by orders"},
            {"id": "customers", "label": "Unique customers", "value": _num(unique.get("unique_customers")), "format": "number", "delta": None, "hint": "customer_unique_id grain"},
            {"id": "delivery", "label": "Delivered share", "value": _share(delivered_orders, status_total), "format": "percent", "delta": None, "hint": "Orders with status delivered"},
            {"id": "review", "label": "Average review score", "value": _num(overview.get("avg_review_score")), "format": "score", "delta": None, "hint": "Average where a review exists"},
        ],
        "monthly": [
            {"month": row["month"], "revenue": _num(row.get("revenue")), "orders": int(_num(row.get("orders")))}
            for row in monthly
        ],
        "orderStatus": [
            {
                "status": str(row.get("status")),
                "orders": int(_num(row.get("orders"))),
                "share": _share(_num(row.get("orders")), status_total),
            }
            for row in statuses
        ],
        "paymentMix": [{"label": str(row.get("label")), "value": _num(row.get("value"))} for row in payments],
        "topCategories": [
            {
                "category": str(row.get("category")),
                "orders": int(_num(row.get("orders"))),
                "revenue": _num(row.get("revenue")),
                "averageTicket": _num(row.get("average_ticket")),
            }
            for row in categories
        ],
        "topStates": [
            {
                "state": str(row.get("state")),
                "customers": int(_num(row.get("customers"))),
                "orders": int(_num(row.get("orders"))),
                "revenue": _num(row.get("revenue")),
                "share": _share(_num(row.get("revenue")), state_total),
            }
            for row in states
        ],
    }


def build_sales(fetch: Fetch, fetch_one: Fetch) -> dict[str, Any]:
    overview = fetch_one("overview")
    period = fetch_one("period")
    monthly = fetch("monthly")
    statuses = fetch("order_status")
    payments = fetch("payment_mix")
    sla = fetch("delivery_sla")
    top_orders = fetch("top_orders", {"limit": 20})

    orders = _num(overview.get("orders"))
    gmv = _num(overview.get("gmv"))
    status_total = sum(_num(row.get("orders")) for row in statuses)
    sla_total = sum(_num(row.get("orders")) for row in sla)
    on_time = _num(next((row.get("orders") for row in sla if row.get("delivery_status") == "on_time"), 0))
    late = _num(next((row.get("orders") for row in sla if row.get("delivery_status") == "late"), 0))
    weighted = sum(_num(row.get("avg_actual_vs_estimated_days")) * _num(row.get("orders")) for row in sla)

    return {
        "meta": _meta(period),
        "kpis": [
            {"id": "gmv", "label": "GMV", "value": gmv, "format": "currency", "delta": None, "hint": "Gold fct_orders.gmv"},
            {"id": "orders", "label": "Orders", "value": orders, "format": "number", "delta": None, "hint": "All statuses"},
            {"id": "aov", "label": "Average order value", "value": (gmv / orders) if orders else 0, "format": "currency", "delta": None, "hint": "GMV / orders"},
        ],
        "monthly": [
            {"month": row["month"], "revenue": _num(row.get("revenue")), "orders": int(_num(row.get("orders")))}
            for row in monthly
        ],
        "orderStatus": [
            {
                "status": str(row.get("status")),
                "orders": int(_num(row.get("orders"))),
                "share": _share(_num(row.get("orders")), status_total),
            }
            for row in statuses
        ],
        "paymentMix": [{"label": str(row.get("label")), "value": _num(row.get("value"))} for row in payments],
        "delivery": {
            "onTimeShare": _share(on_time, sla_total),
            "lateShare": _share(late, sla_total),
            "averageDays": (weighted / sla_total) if sla_total else 0,
            "estimatedVsActual": [
                {"label": str(row.get("delivery_status")), "value": int(_num(row.get("orders")))}
                for row in sla
            ],
        },
        "topOrders": [
            {
                "orderId": str(row.get("order_id")),
                "purchasedAt": str(row.get("purchased_at")),
                "status": str(row.get("status")),
                "items": int(_num(row.get("items"))),
                "paymentType": "mixed",
                "gmv": _num(row.get("gmv")),
            }
            for row in top_orders
        ],
    }


def build_products(fetch: Fetch, fetch_one: Fetch) -> dict[str, Any]:
    period = fetch_one("period")
    kpis = fetch_one("product_kpis")
    categories = fetch("top_categories", {"limit": 30})
    catalog = fetch("product_catalog", {"limit": 40})
    revenue = sum(_num(row.get("revenue")) for row in categories)

    return {
        "meta": _meta(period),
        "kpis": [
            {"id": "products", "label": "Products", "value": _num(kpis.get("products")), "format": "number", "delta": None, "hint": "dim_products"},
            {"id": "categories", "label": "Categories", "value": _num(kpis.get("categories")), "format": "number", "delta": None, "hint": "English names including unknown"},
            {"id": "category_gmv", "label": "Category GMV", "value": revenue, "format": "currency", "delta": None, "hint": "Item price from mart_sales_by_category"},
        ],
        "categories": [
            {
                "category": str(row.get("category")),
                "orders": int(_num(row.get("orders"))),
                "revenue": _num(row.get("revenue")),
                "averageTicket": _num(row.get("average_ticket")),
            }
            for row in categories
        ],
        "catalog": [
            {
                "productId": str(row.get("product_id")),
                "category": str(row.get("category")),
                "orders": int(_num(row.get("orders"))),
                "revenue": _num(row.get("revenue")),
                "averageReview": None if row.get("average_review") is None else _num(row.get("average_review")),
            }
            for row in catalog
        ],
    }


def build_customers(fetch: Fetch, fetch_one: Fetch) -> dict[str, Any]:
    period = fetch_one("period")
    unique = fetch_one("unique_customers")
    repeat = fetch_one("customer_repeat")
    states = fetch("top_states", {"limit": 30})
    monthly = fetch("monthly_new_customers")
    recent = fetch("recent_customers", {"limit": 20})
    state_total = sum(_num(row.get("revenue")) for row in states)
    one_time = _num(repeat.get("one_time"))
    repeats = _num(repeat.get("repeat"))

    return {
        "meta": _meta(period),
        "kpis": [
            {"id": "customers", "label": "Unique customers", "value": _num(unique.get("unique_customers")), "format": "number", "delta": None, "hint": "customer_unique_id"},
            {"id": "repeat", "label": "Repeat share", "value": _share(repeats, one_time + repeats), "format": "percent", "delta": None, "hint": "More than one order"},
        ],
        "states": [
            {
                "state": str(row.get("state")),
                "customers": int(_num(row.get("customers"))),
                "orders": int(_num(row.get("orders"))),
                "revenue": _num(row.get("revenue")),
                "share": _share(_num(row.get("revenue")), state_total),
            }
            for row in states
        ],
        "repeat": [
            {"label": "One-time", "value": one_time},
            {"label": "Repeat", "value": repeats},
        ],
        "monthlyNewCustomers": [{"label": str(row.get("label")), "value": _num(row.get("value"))} for row in monthly],
        "recentCustomers": [
            {
                "customerUniqueId": str(row.get("customer_unique_id")),
                "state": str(row.get("state")),
                "orders": int(_num(row.get("orders"))),
                "lifetimeValue": _num(row.get("lifetime_value")),
                "lastOrderAt": str(row.get("last_order_at")),
            }
            for row in recent
        ],
    }


def build_reviews(fetch: Fetch, fetch_one: Fetch) -> dict[str, Any]:
    period = fetch_one("period")
    mix = fetch("review_sentiment_mix")
    meta = fetch_one("review_model_meta")
    samples = fetch("review_samples")
    try:
        theme_mix = fetch("review_theme_mix")
        theme_meta = fetch_one("review_theme_meta")
    except Exception:
        theme_mix = []
        theme_meta = {}
    scored = _num(meta.get("scored_reviews"))
    tagged = _num(theme_meta.get("tagged_reviews"))
    positive = next((row for row in mix if str(row.get("sentiment", "")).lower() == "positive"), {})
    negative = next((row for row in mix if str(row.get("sentiment", "")).lower() == "negative"), {})

    return {
        "meta": {
            **_meta(period),
            "note": (
                "Sentiment is predicted from review comment text by a Hugging Face model "
                "fine-tuned on Olist. Themes are keyword tags on the same comments "
                "(delivery, packaging, product, price, support). Star ratings were training labels only."
            ),
        },
        "kpis": [
            {
                "id": "scored",
                "label": "Scored comments",
                "value": scored,
                "format": "number",
                "delta": None,
                "hint": str(meta.get("model_name") or "Model not loaded yet"),
            },
            {
                "id": "positive",
                "label": "Positive share",
                "value": _share(_num(positive.get("reviews")), scored),
                "format": "percent",
                "delta": None,
                "hint": "Predicted from text, not copied from stars",
            },
            {
                "id": "negative",
                "label": "Negative share",
                "value": _share(_num(negative.get("reviews")), scored),
                "format": "percent",
                "delta": None,
                "hint": "1-2 star comments used as negative labels in training",
            },
            {
                "id": "themes",
                "label": "Comments with a theme",
                "value": tagged,
                "format": "number",
                "delta": None,
                "hint": "Keyword tags; one comment can match several themes",
            },
        ],
        "sentimentMix": [
            {
                "label": str(row.get("sentiment")),
                "value": _num(row.get("reviews")),
                "confidence": _num(row.get("avg_confidence")),
            }
            for row in mix
        ],
        "model": {
            "name": str(meta.get("model_name") or ""),
            "version": str(meta.get("model_version") or ""),
            "processedAt": str(meta.get("processed_at") or ""),
        },
        "themeMix": [
            {
                "label": THEME_LABELS.get(str(row.get("theme")), str(row.get("theme"))),
                "value": _num(row.get("reviews")),
                "mentions": _num(row.get("mentions")),
            }
            for row in theme_mix
        ],
        "samples": [
            {
                "reviewId": f"{row.get('review_id')}:{row.get('order_id')}",
                "orderId": str(row.get("order_id")),
                "stars": int(_num(row.get("review_score"))),
                "sentiment": str(row.get("sentiment")),
                "confidence": _num(row.get("sentiment_confidence")),
                "comment": str(row.get("comment") or ""),
            }
            for row in samples
        ],
    }
