from app.sql_guard import validate_select
from app.themes import extract_themes


def test_delivery_and_price_can_both_match() -> None:
    hits = extract_themes("A entrega atrasou e o preco estava caro demais")
    themes = {theme for theme, _term in hits}
    assert "delivery" in themes
    assert "price" in themes
    assert "other" not in themes


def test_unmatched_comment_is_other() -> None:
    hits = extract_themes("Gostei muito, voltarei a comprar nesta loja sim!")
    assert hits == [("other", "")]


def test_short_text_is_skipped() -> None:
    assert extract_themes("ok") == []


def test_guard_allows_review_themes() -> None:
    sql = validate_select("SELECT theme, COUNT(*) AS n FROM GOLD.review_themes GROUP BY theme")
    assert "REVIEW_THEMES" in sql.upper()
    assert "LIMIT" in sql.upper()
