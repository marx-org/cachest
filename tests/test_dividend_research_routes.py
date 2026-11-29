"""§294/§22 — cachest forwards the audited dividend metadata with scoped keys.

The openst#29 currency field rides inside the cached body (the edge is a proxy),
so the guard here is that the OPENST_DIVIDENDS route exists and that listing /
query variants get distinct cache keys (venue kept, no collisions).
"""
from pathlib import Path

import yaml

from keys import cache_key

CONFIG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text())


def _route(name: str) -> dict:
    for r in CONFIG["routes"]:
        if r["name"] == name:
            return r
    raise AssertionError(f"route {name} not configured")


def test_openst_dividends_route_is_configured():
    r = _route("OPENST_DIVIDENDS")
    assert r["path"] == "/dividends/{ticker}"
    assert "openst" in r["url"]


def test_listing_isolation_keeps_venue_suffixes():
    # AAPL.US and AAPL are different listings and must not share a key.
    assert cache_key("/dividends/{ticker}", {"ticker": "AAPL.US"}) != cache_key(
        "/dividends/{ticker}", {"ticker": "AAPL"}
    )


def test_query_isolation_does_not_collide():
    base = cache_key("/dividends/{ticker}", {"ticker": "CLX"})
    ranged = cache_key(
        "/dividends/{ticker}",
        {"ticker": "CLX"},
        {"start": "2020-01-01", "end": "2026-11-01"},
    )
    assert base != ranged


def test_no_duplicate_dividend_route():
    names = [r["name"] for r in CONFIG["routes"] if r["name"].startswith("OPENST_DIVIDEND")]
    assert len(names) == len(set(names))