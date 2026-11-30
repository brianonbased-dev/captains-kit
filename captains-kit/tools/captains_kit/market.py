"""conditions(ticker): read-only snapshot from Kalshi's public market API and Coinbase's public price.

No keys, no accounts, no orders. Two public GETs (three with the window-open candle).
Output is conditions and record lookups, never an instruction.
"""
import json
import urllib.request
from datetime import datetime, timezone

from . import record

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
COINBASE = "https://api.exchange.coinbase.com"
SERIES = {"BTC": "KXBTC15M", "ETH": "KXETH15M"}


def _get(url, timeout=10):
    req = urllib.request.Request(url, headers={"User-Agent": "captains-kit/0.1 (read-only)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def _ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def _f(x):
    try:
        return None if x in (None, "") else float(x)
    except (TypeError, ValueError):
        return None


def resolve_market(ticker, get=_get, now=None):
    t = (ticker or "BTC").upper()
    if t in SERIES:
        t = SERIES[t]
    if "-" in t:
        return get(f"{KALSHI}/markets/{t}")["market"]
    ms = get(f"{KALSHI}/markets?series_ticker={t}&status=open&limit=5").get("markets") or []
    if not ms:
        raise LookupError(f"no open market in series {t}")
    # Kalshi keeps the just-closed market listed as open for ~30-45 s
    # after its close (#221). It is not a live window: drop every market
    # whose close_time is at or before now before picking the earliest.
    now = now or datetime.now(timezone.utc)
    ordered = sorted(ms, key=lambda m: m["close_time"])
    live = [m for m in ordered if _ts(m["close_time"]) > now]
    if live:
        return live[0]
    # Only closed markets came back: return the earliest, marked, so
    # conditions() can say the window closed and to retry — never hand
    # a captain a dead ticker in silence.
    m = dict(ordered[0])
    m["_closed_fallback"] = True
    return m


def conditions(ticker="BTC", get=_get, now=None):
    now = now or datetime.now(timezone.utc)
    m = resolve_market(ticker, get, now=now)
    asset = "ETH" if m["ticker"].startswith("KXETH") else "BTC"
    prod = f"{asset}-USD"
    spot = _f(get(f"{COINBASE}/products/{prod}/ticker").get("price"))
    open_t, close_t = _ts(m["open_time"]), _ts(m["close_time"])
    cb_open = None
    try:
        st = open_t.strftime("%Y-%m-%dT%H:%M:%SZ")
        c = get(f"{COINBASE}/products/{prod}/candles?granularity=60&start={st}&end={st}")
        ep = int(open_t.timestamp())
        cb_open = next((float(k[3]) for k in c if int(k[0]) == ep), None)
    except Exception:  # candle is optional context
        cb_open = None
    line = _f(m.get("floor_strike"))
    mins_left = max(0.0, (close_t - now).total_seconds() / 60)
    out = {
        "ticker": m["ticker"], "asset": asset, "status": m.get("status"),
        "open_time_utc": m["open_time"], "close_time_utc": m["close_time"],
        "minutes_left": round(mins_left, 2),
        "line": line, "line_posted": line is not None,
        "spot_coinbase": spot,
        "d_dollars": round(spot - line, 2) if (spot is not None and line is not None) else None,
        "distance_from_line_pct": round(abs(spot - line) / spot * 100, 4) if (spot and line) else None,
        "coinbase_window_open": cb_open,
        "distance_from_cb_open_pct": round((spot - cb_open) / spot * 100, 4) if (spot and cb_open) else None,
        "ask_over_cents": None, "ask_under_cents": None,
        "result": m.get("result") or None,
        "outcome": {"yes": "over", "no": "under"}.get((m.get("result") or "").lower()),
        "settlement_rule": "60-second average of CF Benchmarks BRTI before close vs the line; Coinbase spot is not the settlement",
        "sources": {"kalshi": f"{KALSHI}/markets/{m['ticker']}", "coinbase": f"{COINBASE}/products/{prod}/ticker"},
        "fetched_at_utc": now.isoformat().replace("+00:00", "Z"),
    }
    ya, na = _f(m.get("yes_ask_dollars")), _f(m.get("no_ask_dollars"))
    for side, a in (("over", ya), ("under", na)):
        if a is not None:
            out[f"ask_{side}_cents"] = round(a * 100, 2)
            if 0 < a < 1:
                fx = record.fee(a, 1)
                out[f"{side}_one_contract"] = {k: fx[k] for k in (
                    "payout_multiple", "fee_order_dollars", "all_in_cost_dollars",
                    "net_if_wins_dollars", "break_even_exit_cents", "fee_trap")}
    weather = []
    if m.get("_closed_fallback"):
        weather.append(f"window closed at {m['close_time']}: the next window isn't listed yet, so retry in a few seconds")
    if not out["line_posted"]:
        weather.append("line not posted yet: any open-side number is an estimate, not a line")
    if out["distance_from_line_pct"] is not None and out["distance_from_line_pct"] < 0.1:
        weather.append("price within 0.1% of the line (the line is what settlement turns on)")
    if out["distance_from_cb_open_pct"] is not None and abs(out["distance_from_cb_open_pct"]) < 0.1:
        weather.append("price within 0.1% of the window open: the flip grid's top band (coin-toss weather)")
    if (ya and ya >= 0.99) or (na and na >= 0.99):
        weather.append("an ask at or above 99c: fee + modeled slippage exceed the 1c a win pays")
    out["weather"] = weather
    if out["distance_from_cb_open_pct"] is not None and mins_left > 0:
        out["flip_lookup"] = record.flip_lookup(max(mins_left, 0.01), abs(out["distance_from_cb_open_pct"]), asset)
    if spot and line and mins_left > 0:
        out["distance_from_strike_pct"] = round(abs(spot - line) / line * 100, 4)
        out["line_lookup"] = record.line_lookup(max(mins_left, 0.01), out["distance_from_strike_pct"], asset)
    # A boundary pull must not return a thinner object in silence
    # (#232): when a lookup block is absent, it is present as explicit
    # nulls with the reason, and a closed window says so outright.
    closed = (m.get("status") or "active") != "active" or mins_left <= 0
    if closed:
        out["window_state"] = ("closed: this window has ended. The flip and line lookups price a live "
                                "window, so they appear as nulls with reasons; the outcome (result) "
                                "finalizes within about a minute of the close.")
    if "flip_lookup" not in out:
        out["flip_lookup"] = {"rate_pct": None, "n": None, "reason":
                              "window closed — the flip grid prices a live window against its Coinbase open"
                              if closed else
                              "no Coinbase window open available for this market, so no open-basis distance exists to look up"}
    if "line_lookup" not in out:
        out["line_lookup"] = {"hold_pct": None, "n": None, "reason":
                              "window closed — the line table prices a live window against its strike"
                              if closed else
                              "no line or spot available for this market, so no strike-basis distance exists to look up"}
    out["framing"] = "Conditions and track records only. Paper book only. Not financial advice."
    return out
