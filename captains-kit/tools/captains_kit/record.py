"""Fee arithmetic and record lookups from core/data/*.json. Pure functions, stdlib only."""
import json
import math
import os
from pathlib import Path

KIT_ROOT = Path(os.environ.get("CKIT_ROOT", Path(__file__).resolve().parents[2]))
DATA_DIR = KIT_ROOT / "core" / "data"
MIN_N = 30  # the kit never quotes a rate whose n is known to be under 30


def load(name):
    with open(DATA_DIR / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)


def _price(p):
    """The dual-unit rule, stated once: a price under 1 is dollars
    (0.01 = 1c; sub-cent dollars like 0.005 are allowed); an integer
    1-100 is cents — 1 means 1c and 100 means $1.00, the trap price,
    which returns its arithmetic instead of an error (#230: the
    boundary prices are the ones captains most need to check).
    Anything else refuses, with the rule and the fix in the message."""
    p = float(p)
    if p == int(p) and 1 <= p <= 100:
        return p / 100.0
    if 1.5 < p <= 100:
        return p / 100.0  # fractional cents, as before
    if 0.0 < p < 1.0:
        return p
    raise ValueError(
        f"price {p:g} not understood: give dollars under 1 (0.40 = 40c, "
        "sub-cent like 0.005 allowed) or whole cents 1-100 (1 = 1c, "
        "100 = the $1.00 trap price)")


def order_fee(price, contracts):
    """Kalshi fee for one order, rounded up to the cent (calls/engine/fees.py kalshi_fee_order)."""
    f = load("fees")
    x = f["fee_rate"] * contracts * price * (1 - price) * 100
    return math.ceil(float(f"{x:.8f}")) / 100


def fee(price, contracts=1):
    """All-in arithmetic for buying `contracts` at `price`. Returns a dict of dollars and cents."""
    f = load("fees")
    p = _price(price)
    n = int(contracts)
    if n < 1:
        raise ValueError("contracts must be >= 1")
    slip = f["slippage_per_contract_dollars"]
    fee_in = order_fee(p, n)
    marginal = f["fee_rate"] * p * (1 - p)
    cost = n * p + fee_in + slip * n
    # break-even exit: lowest whole-cent sale that nets >= 0 (fee + slip both sides)
    be = None
    for c in range(1, 100):
        x = c / 100
        if n * x - order_fee(x, n) - slip * n - cost >= -1e-12:
            be = x
            break
    win_net = n * 1.0 - cost  # settlement pays $1, no exit fee at settlement
    return {
        "price_cents": round(p * 100, 3),
        "contracts": n,
        "payout_multiple": round(1 / p, 2),
        "fee_order_dollars": fee_in,
        "fee_marginal_per_contract_cents": round(marginal * 100, 3),
        "slippage_dollars": round(slip * n, 2),
        "all_in_cost_dollars": round(cost, 4),
        "net_if_wins_dollars": round(win_net, 4),
        "net_if_loses_dollars": round(-cost, 4),
        "break_even_exit_cents": None if be is None else int(round(be * 100)),
        "fee_trap": p >= f["fee_trap_price"] - 1e-12,
        "trap_note": ("At this price the win pays less than fee plus modeled slippage: "
                      "a winning ticket still loses money in the channel's accounting.")
                     if win_net < 0 else None,
        "basis": "Kalshi fee 0.07*P*(1-P) rounded up per order + 1c modeled slippage per contract "
                 "(calls/engine/fees.py). Arithmetic, not a rate.",
        "source": f["source"],
    }


def _band(value, bands):
    v = abs(value)
    for i, (lo, hi) in enumerate(bands):
        if lo <= v < (hi if hi is not None else float("inf")):
            return i
    return None


def flip_lookup(minutes_left, distance_pct, asset="BTC"):
    """P(flip) from the ETH flip grid. distance_pct = |price - Coinbase window open| / price * 100."""
    g = load("flip_grid")
    m = float(minutes_left)
    rows = sorted(int(k) for k in g["rows"])
    # conservative: use the nearest grid row with at least this many minutes left
    cand = [r for r in rows if r >= m]
    if not cand or m <= 0:
        return {"rate_pct": None, "reason": f"minutes_left must be in (0, {max(rows)}]"}
    row = min(cand)
    bi = _band(distance_pct, g["distance_bands_pct"])
    out = {
        "basis_label": "basis: Coinbase open (ETH grid; distance from the window's Coinbase open, not the Kalshi line)",
        "measures": "P(flip): window closes on the other side of its Coinbase OPEN",
        "row_minutes_left": row,
        "row_note": None if row == m else f"no {m:g}-minute row; used the {row}-minute row (more time left = more flip, the conservative side)",
        "basis": g["basis"],
        "eth_only": True,
        "asset_measured": "ETH",
        "source": g["source"],
    }
    if bi is None:
        out.update(rate_pct=None, reason="distance beyond 1.25% is outside the grid; the record has no cell")
        return out
    lo, hi = g["distance_bands_pct"][bi]
    out["band_pct"] = [lo, hi]
    cell = g["rows"][str(row)][bi]
    if cell is None:
        out.update(rate_pct=None, n=None, reason="cell had n<100 in the study and is not read")
        return out
    rate, n = cell
    out.update(rate_pct=rate, n=n, n_floor=None if n is not None else g["n_floor"],
               n_note=None if n is not None else g["n_floor_note"])
    if asset.upper() == "BTC":
        out["asked_asset_note"] = ("asked for BTC; this grid measures ETH — no cell in it is a BTC "
                                   "measurement. The BTC figure appears only as the labeled "
                                   "3-minute cross-check, for comparison.")
        out["btc_warning"] = g["btc_note"]
        if row == 3:
            x = g["btc_cross_check"]
            bj = _band(distance_pct, [(a, b) for a, b in x["bands_pct"]])
            if bj is not None:
                out["btc_3min_cross_check_pct"] = x["BTC"][bj]
                out["btc_3min_cross_check_band_pct"] = x["bands_pct"][bj]
    return out


def line_lookup(minutes_left, distance_pct, asset="BTC"):
    """P(settle on the current side) vs the Kalshi strike. distance_pct = |spot - strike| / strike * 100."""
    g = load("line_direction")
    m = float(minutes_left)
    rows = sorted(int(k) for k in g["rows"])
    base = {
        "basis_label": "basis: Kalshi strike (the line); BTC rounds Nov 18-21, closing before 2026-11-22 00:00 MST",
        "measures": "P(hold): the round settles on the side of the Kalshi strike that price is on now",
        "basis": g["basis"],
        "asset_asked": asset.upper(),
        "source": g["source"],
    }
    if asset.upper() != "BTC":
        base.update(hold_pct=None, n=None, reason="no ETH Kalshi rounds in the repo; the line table is BTC only")
        return base
    cand = [r for r in rows if r >= m]
    if not cand or m <= 0:
        base.update(hold_pct=None, n=None, reason=f"minutes_left must be in (0, {max(rows)}]: the table's rows are the poster's marks",
                    row_note=(f"the table's earliest row is the {max(rows)}-minutes-left mark; before it there is "
                              "no row to quote, so the nulls above are the table's edge, not a missing read")
                    if m > max(rows) else None)
        return base
    row = min(cand)
    r = g["rows"][str(row)]
    base.update(row_minutes_left=row, row_mark=r["mark"], row_minutes_left_median=r["minutes_left_median"],
                row_note=None if row == m else (f"no {m:g}-minute row (rows are the poster's marks: "
                                                f"{', '.join(str(x) for x in sorted(rows, reverse=True))}); used the {row}-minute row "
                                                "(more time left, the conservative side)"))
    bi = _band(distance_pct, g["distance_bands_pct"])
    if bi is None:
        base.update(hold_pct=None, n=None, reason="distance beyond 1.25% is outside the table")
        return base
    base["band_pct"] = g["distance_bands_pct"][bi]
    c = r["cells"][bi]
    if c["hold_pct"] is None:
        base.update(hold_pct=None, n=c["n"], reason=f"too few to quote (n={c['n']} < {g['n_min']})")
        return base
    base.update(hold_pct=c["hold_pct"], flip_pct=round(100 - c["hold_pct"], 1), n=c["n"], ci95_pct=c["ci95_pct"])
    return base


def seam_lookup(prev_close_pct, asset="pooled"):
    """Next window's Over rate by previous close vs its own Coinbase open (signed %)."""
    s = load("seam_bands")
    v = float(prev_close_pct)
    hit = None
    for b in s["bands"]:
        lo, hi = b["band_pct"]
        lo = -float("inf") if lo is None else lo
        hi = float("inf") if hi is None else hi
        if lo < v <= hi or (lo == -float("inf") and v <= hi):
            hit = b
            break
    if hit is None:
        return {"rate_pct": None, "reason": "no band"}
    a = asset.lower()
    out = {"band": hit["label"], "basis": s["basis"], "pooled": True, "source": s["source"]}
    if a in ("btc", "eth"):
        out["asset"] = a.upper()
        out["over_pct"] = hit[f"{a}_over_pct"]
        n = hit.get(f"{a}_n")
        approx = False
        if n is None:
            n = hit.get(f"{a}_n_approx")
            approx = n is not None
        out["n"] = n
        out["n_note"] = ("approximate, per source ('n~230, thin')" if approx
                         else (None if n is not None else s["per_asset_n_note"]))
        out["pooled_over_pct"], out["pooled_n"] = hit["pooled_over_pct"], hit["n"]
        if a == "btc" and hit.get("btc_coin_flip"):
            out["coin_flip"] = True
            out["note"] = hit["note"]
    else:
        out.update(asset="BTC+ETH pooled", over_pct=hit["pooled_over_pct"], n=hit["n"])
        if hit.get("note"):
            out["note"] = hit["note"]
    if hit.get("coin_flip"):
        out["coin_flip"] = True
    out["reading"] = "a base-rate prior at the open, not an edge; the window's own tape takes over"
    return out


RETIRED_LABEL = "retired from print on Nov 21; the channel no longer quotes it"


def retired_rows():
    """Every core/data row carrying retired_from_print: (data_file, row)."""
    out = []
    for p in sorted(DATA_DIR.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))

        def walk(x):
            if isinstance(x, dict):
                if isinstance(x.get("retired_from_print"), dict):
                    out.append((p.name, x))
                for v in x.values():
                    walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)
        walk(d)
    return out


def tier_lookup(tier=None, slot=None):
    """Tier rows from tier_rates.json, filtered by tier/slot (case-insensitive).

    A row the engine retired from print comes back with `retired: true`, a
    top-level `label`, `quotable: false`, and its `retired_from_print`
    citation. The record is kept; it is not re-scored and not for quoting."""
    rows = []
    for r in load("tier_rates")["tiers"]:
        if tier and tier.upper() not in r["tier"].upper():
            continue
        if slot and slot.lower() != str(r.get("slot", "")).lower():
            continue
        out = dict(r)
        ret = r.get("retired_from_print")
        out["retired"] = bool(ret)
        out["quotable"] = quotable(r)
        if ret:
            out = {"label": ret.get("label") or RETIRED_LABEL, **out}
        rows.append(out)
    return {"tiers": rows, "n_rows": len(rows)}


def quotable(rate_record):
    """True when a rate may be quoted: n known >= 30, or a source n-floor >= 30.
    A rate retired from print is never quotable, whatever its n."""
    if rate_record.get("retired_from_print"):
        return False
    n = rate_record.get("n")
    floor = rate_record.get("n_floor")
    return (n is not None and n >= MIN_N) or (n is None and floor is not None and floor >= MIN_N)
