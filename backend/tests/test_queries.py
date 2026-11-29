from app.queries import FORBIDDEN_SQL, QUERIES, assert_read_only_catalog, sql_for


def test_catalog_is_select_only() -> None:
    assert_read_only_catalog()
    assert "overview" in QUERIES
    assert "INSERT" not in sql_for("overview").upper()


def test_unknown_query_is_rejected() -> None:
    try:
        sql_for("drop_everything")
    except KeyError:
        return
    raise AssertionError("unknown query names must be rejected")


def test_forbidden_keywords_listed() -> None:
    assert "DROP" in FORBIDDEN_SQL
    assert "INSERT" in FORBIDDEN_SQL
