from app.sql_guard import SqlGuardError, validate_select


def test_allows_gold_select() -> None:
    sql = validate_select("SELECT gmv, orders FROM GOLD.mart_overview")
    assert "LIMIT" in sql.upper()
    assert "MART_OVERVIEW" in sql.upper()


def test_blocks_drop() -> None:
    try:
        validate_select("DROP TABLE GOLD.fct_orders")
    except SqlGuardError:
        return
    raise AssertionError("DROP must be blocked")


def test_blocks_unknown_table() -> None:
    try:
        validate_select("SELECT * FROM GOLD.secret_payroll")
    except SqlGuardError:
        return
    raise AssertionError("unknown tables must be blocked")


def test_blocks_second_statement() -> None:
    try:
        validate_select("SELECT gmv FROM GOLD.mart_overview; SELECT 1")
    except SqlGuardError:
        return
    raise AssertionError("multiple statements must be blocked")


def test_caps_limit() -> None:
    sql = validate_select("SELECT * FROM GOLD.fct_orders LIMIT 5000")
    assert "LIMIT 200" in sql.upper()
