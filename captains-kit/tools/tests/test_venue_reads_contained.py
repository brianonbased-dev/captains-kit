"""The kit reads no venue: the venue reader is switched off in code (2026-12-17).

Fault-first: each assertion fails on the tree before the containment (a
venue host in the module, a network import, an entry point that returns a
snapshot when handed a getter).
"""
import ast
import re
from pathlib import Path

import pytest
from captains_kit import market

TOOLS = Path(__file__).resolve().parents[1]
PKG = TOOLS / "captains_kit"
VENUE = re.compile(r"(?:https?|wss?)://[A-Za-z0-9.-]*(?:kalshi|coinbase|deribit|okx)\.[A-Za-z]+", re.I)
NET_MODULES = {"urllib", "urllib.request", "http", "http.client", "socket", "requests", "httpx", "aiohttp", "websocket", "websockets"}


def _getter_that_must_not_run(*_a, **_k):
    raise AssertionError("a venue getter ran: the module built a request")


def test_entry_points_raise_before_any_request():
    for fn in (market.conditions, market.resolve_market):
        with pytest.raises(market.VenueReadContained):
            fn("BTC", get=_getter_that_must_not_run)
        with pytest.raises(market.VenueReadContained):
            fn()


def test_switch_is_on_and_module_has_no_network_capability():
    assert market._VENUE_READ_CONTAINMENT is True
    src = (PKG / "market.py").read_text(encoding="utf-8")
    assert not VENUE.search(src), "venue host in the contained module"
    imported = set()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Import):
            imported |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module)
    assert not (imported & NET_MODULES), imported & NET_MODULES


def test_no_kit_module_names_a_venue_host():
    hits = []
    for p in sorted(PKG.rglob("*.py")):
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if VENUE.search(line):
                hits.append(f"{p.relative_to(TOOLS)}:{i}")
    assert hits == [], hits
