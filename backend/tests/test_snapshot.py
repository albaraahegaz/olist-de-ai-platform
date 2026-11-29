from app import snapshot


def test_write_then_read_without_builder(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(snapshot, "CACHE_DIR", tmp_path)
    payload = {
        "meta": {"source": "gold", "note": "test"},
        "kpis": [{"id": "gmv", "value": 1}],
    }
    snapshot.write("overview", payload)
    loaded = snapshot.read("overview")
    assert loaded is not None
    assert loaded["kpis"][0]["value"] == 1
    assert loaded["meta"]["cache"] == "snapshot"
    assert loaded["meta"]["snapshotAt"]


def test_status_not_ready_until_all_pages(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(snapshot, "CACHE_DIR", tmp_path)
    snapshot.write("overview", {"meta": {}})
    info = snapshot.status()
    assert info["pages"]["overview"]
    assert info["ready"] is False


def test_serve_uses_disk_and_skips_builder(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(snapshot, "CACHE_DIR", tmp_path)
    snapshot.write("overview", {"meta": {}, "kpis": [{"id": "gmv", "value": 9}]})
    called = {"n": 0}

    def boom() -> dict:
        called["n"] += 1
        raise AssertionError("builder should not run on a cache hit")

    monkeypatch.setitem(snapshot.PAGES, "overview", boom)
    loaded = snapshot.serve("overview")
    assert called["n"] == 0
    assert loaded["kpis"][0]["value"] == 9
