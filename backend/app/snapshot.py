"""Disk snapshot of Gold dashboard payloads. Opening pages does not wake Snowflake."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from app.db import fetch, fetch_one
from app.services import (
    build_customers,
    build_overview,
    build_products,
    build_reviews,
    build_sales,
)

CACHE_DIR = Path(__file__).resolve().parents[1] / "cache"
PAGES: dict[str, Callable[..., dict[str, Any]]] = {
    "overview": lambda: build_overview(fetch, fetch_one),
    "sales": lambda: build_sales(fetch, fetch_one),
    "products": lambda: build_products(fetch, fetch_one),
    "customers": lambda: build_customers(fetch, fetch_one),
    "reviews": lambda: build_reviews(fetch, fetch_one),
}


def _path(name: str) -> Path:
    return CACHE_DIR / f"{name}.json"


def _stamp(payload: dict[str, Any], cache: str) -> dict[str, Any]:
    meta = dict(payload.get("meta") or {})
    meta["cache"] = cache
    if "snapshotAt" not in meta:
        meta["snapshotAt"] = datetime.now(timezone.utc).isoformat()
    payload = dict(payload)
    payload["meta"] = meta
    return payload


def read(name: str) -> dict[str, Any] | None:
    path = _path(name)
    if not path.exists():
        return None
    payload = json.loads(path.read_text(encoding="utf-8"))
    return _stamp(payload, "snapshot")


def write(name: str, payload: dict[str, Any]) -> dict[str, Any]:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    stamped = _stamp(payload, "gold")
    stamped["meta"]["snapshotAt"] = datetime.now(timezone.utc).isoformat()
    stamped["meta"]["cache"] = "snapshot"
    _path(name).write_text(json.dumps(stamped, default=str), encoding="utf-8")
    return stamped


def status() -> dict[str, Any]:
    pages = {}
    latest: str | None = None
    for name in PAGES:
        path = _path(name)
        if not path.exists():
            pages[name] = None
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            stamp = (payload.get("meta") or {}).get("snapshotAt")
        except json.JSONDecodeError:
            stamp = None
        pages[name] = stamp
        if stamp and (latest is None or stamp > latest):
            latest = stamp
    return {
        "snapshotAt": latest,
        "ready": all(pages.values()),
        "pages": pages,
    }


def serve(name: str) -> dict[str, Any]:
    cached = read(name)
    if cached:
        return cached
    return write(name, PAGES[name]())


def refresh() -> dict[str, Any]:
    errors: dict[str, str] = {}
    for name, builder in PAGES.items():
        try:
            write(name, builder())
        except Exception as exc:  # noqa: BLE001
            errors[name] = str(exc)
    result = status()
    result["errors"] = errors
    return result
