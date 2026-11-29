from app.services import build_overview


def test_overview_shape() -> None:
    def fetch(name, params=None):
        if name == "monthly":
            return [{"month": "2018-01", "revenue": 100, "orders": 2}]
        if name == "order_status":
            return [{"status": "delivered", "orders": 8}, {"status": "canceled", "orders": 2}]
        if name == "payment_mix":
            return [{"label": "credit_card", "value": 5}]
        if name == "top_categories":
            return [{"category": "bed_bath", "orders": 3, "revenue": 30, "average_ticket": 10}]
        if name == "top_states":
            return [{"state": "SP", "customers": 4, "orders": 6, "revenue": 60}]
        return []

    def fetch_one(name, params=None):
        if name == "overview":
            return {"orders": 10, "customers": 7, "gmv": 100, "avg_review_score": 4.2}
        if name == "unique_customers":
            return {"unique_customers": 9}
        if name == "period":
            return {"period_start": "2017-01-01", "period_end": "2018-08-31"}
        return {}

    payload = build_overview(fetch, fetch_one)
    assert payload["meta"]["source"] == "gold"
    assert payload["kpis"][0]["id"] == "gmv"
    assert payload["kpis"][1]["value"] == 10
    assert payload["orderStatus"][0]["share"] == 0.8
    assert payload["monthly"][0]["month"] == "2018-01"
