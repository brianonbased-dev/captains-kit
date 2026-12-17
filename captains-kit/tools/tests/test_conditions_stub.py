"""The conditions tool is stubbed: no network, no market.conditions call."""
import io
import json
from contextlib import redirect_stdout

from captains_kit import api, cli, market, mcp_server

SUSPENDED = api.SUSPENDED_CONDITIONS


def test_conditions_through_api_cli_and_mcp_makes_no_network_call(monkeypatch):
    def boom(*_a, **_k):
        raise AssertionError("market.conditions must not be called")

    monkeypatch.setattr(market, "conditions", boom)

    import socket
    import urllib.request

    def no_sock(*_a, **_k):
        raise AssertionError("network socket opened")

    def no_urlopen(*_a, **_k):
        raise AssertionError("urllib.request.urlopen called")

    monkeypatch.setattr(socket, "socket", no_sock)
    monkeypatch.setattr(urllib.request, "urlopen", no_urlopen)

    out = api.call("conditions", {"ticker": "BTC"})
    assert out["suspended"] is True
    assert out["error"] == SUSPENDED
    assert SUSPENDED in out["message"]

    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = cli.main(["conditions", "BTC"])
    if rc not in (None, 0):
        raise AssertionError(f"CLI conditions exited {rc}")
    printed = buf.getvalue()
    assert SUSPENDED in printed
    payload = json.loads(printed)
    assert payload["suspended"] is True

    rpc = mcp_server.handle({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": "conditions", "arguments": {"ticker": "ETH"}},
    })
    assert rpc["result"]["isError"] is False
    text = rpc["result"]["content"][0]["text"]
    assert SUSPENDED in text
    listed = mcp_server.handle({
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list",
    })
    desc = next(t["description"] for t in listed["result"]["tools"] if t["name"] == "conditions")
    assert desc == SUSPENDED
