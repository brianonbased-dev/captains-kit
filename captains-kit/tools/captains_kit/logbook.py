"""The paper Logbook: append-only JSONL on your own machine, hash-chained.

"We never host your knowledge; where you live is where it lives."

Rules enforced here:
- The tool stamps every entry with its own clock (UTC). Callers cannot supply a timestamp.
- A `read` (the pre-settlement journal) is refused at or after the window's close_time.
- One position per window: at most one read with side over/under per ticker.
- A `settle` needs a prior read for that ticker and is refused before close_time.
- Fees are charged on every entry exactly as fees.py models them (+1c slippage).
- Paper only: there is no code path that touches a real account.
"""
import hashlib
import json
import math
import os
import time
from datetime import datetime, timezone
from pathlib import Path

from . import record

DEFAULT_SETUP = {
    "_label": "Setup PARAMETERS chosen by the human (defaults shown). Not measurements.",
    "paper_bankroll_dollars": 1000.0,
    "stake_fraction_of_current_bankroll": 0.01,
    "assets": ["BTC", "ETH"],
    "posture": "exclusion-first; coin-toss weather is a sit-out condition",
    "reporting_cadence": "daily",
    "improvement_suggestions": "on (drafted locally; the human ferries them)",
}

SIDES = ("over", "under", "sit_out")


def _now():
    override = os.environ.get("CKIT_FAKE_NOW")  # tests only
    if override:
        return datetime.fromisoformat(override.replace("Z", "+00:00"))
    return datetime.now(timezone.utc)


def _parse_ts(s):
    return datetime.fromisoformat(str(s).replace("Z", "+00:00"))


def logbook_dir(path=None):
    d = Path(path or os.environ.get("CKIT_LOGBOOK_DIR") or "./logbook").expanduser()
    d.mkdir(parents=True, exist_ok=True)
    return d


def _file(d):
    return d / "logbook.jsonl"


def _entries(d):
    f = _file(d)
    if not f.exists():
        return []
    return [json.loads(line) for line in f.read_text(encoding="utf-8").splitlines() if line.strip()]


def _hash(obj):
    body = {k: v for k, v in obj.items() if k != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


_LOCK_STALE_S = 60  # a lockfile older than this is a dead writer's, and is broken
_LOCK_WAIT_S = 10   # a live writer holds the lock for milliseconds; this is generous


def _acquire_lock(d):
    """Exclusive append lock: a lockfile beside the logbook, O_EXCL.

    _write's read-tail -> append is not atomic; two writers racing it
    stamped the same seq off the same prev_hash and forked a real
    logbook (Dogfood Captain's, 2026-12-06). The lock serializes the
    critical section. A lock older than _LOCK_STALE_S belongs to a
    writer that died holding it and is broken, by name, here.
    """
    lock = d / "logbook.lock"
    deadline = time.time() + _LOCK_WAIT_S
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            return fd, lock
        except FileExistsError:
            try:
                if time.time() - lock.stat().st_mtime > _LOCK_STALE_S:
                    lock.unlink()
                    continue
            except FileNotFoundError:
                continue
            if time.time() > deadline:
                raise LogbookError("the logbook is locked by another writer; retry in a moment")
            time.sleep(0.01)


def _write(d, entry):
    fd, lock = _acquire_lock(d)
    try:
        rows = _entries(d)
        entry["seq"] = len(rows) + 1
        entry["written_at"] = _now().isoformat().replace("+00:00", "Z")
        entry["prev_hash"] = rows[-1]["hash"] if rows else "genesis"
        entry["hash"] = _hash(entry)
        with open(_file(d), "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return entry
    finally:
        os.close(fd)
        lock.unlink(missing_ok=True)


def chain_status(d):
    """The chain's verdict, in three words: ok, break, or fork.

    A FORK is the concurrent-append shape: a row whose seq and
    prev_hash both duplicate an earlier row's — two writers raced
    the append before the lock existed. It is not an edit: both
    rows' hashes verify. A BREAK is everything else (a hash that
    does not recompute, a prev_hash that points nowhere it
    should): the tamper verdict. Returns {"status", "at_seq",
    "fork_rows"} — at_seq is the duplicated seq for a fork, the
    failing row's position for a break, None when ok.
    """
    prev = "genesis"
    seen = {}  # seq -> (position, prev_hash)
    for i, e in enumerate(_entries(d), 1):
        if _hash(e) != e.get("hash"):
            return {"status": "break", "at_seq": i, "fork_rows": None}
        if e.get("prev_hash") != prev or e.get("seq") != i:
            prior = seen.get(e.get("seq"))
            if prior and prior[1] == e.get("prev_hash"):
                return {"status": "fork", "at_seq": e.get("seq"),
                        "fork_rows": [prior[0], i]}
            return {"status": "break", "at_seq": i, "fork_rows": None}
        seen[e["seq"]] = (i, e.get("prev_hash"))
        prev = e["hash"]
    return {"status": "ok", "at_seq": None, "fork_rows": None}


def verify_chain(d):
    st = chain_status(d)
    if st["status"] == "ok":
        return True, None
    if st["status"] == "fork":
        return False, st["fork_rows"][1]
    return False, st["at_seq"]


def setup(d):
    for e in reversed(_entries(d)):
        if e["type"] == "setup":
            return e["setup"]
    return None


def bankroll(d):
    s = setup(d) or DEFAULT_SETUP
    b = float(s["paper_bankroll_dollars"])
    for e in _entries(d):
        if e["type"] == "settle":
            b += e["pnl_dollars"]
    return round(b, 4)


def stake_contracts(d, price):
    s = setup(d) or DEFAULT_SETUP
    risk = bankroll(d) * float(s["stake_fraction_of_current_bankroll"])
    return max(1, math.floor(risk / price + 1e-9))


class LogbookError(ValueError):
    pass


def _check_agent(a):
    if not isinstance(a, str) or ":" not in a or not all(a.split(":", 1)):
        raise LogbookError("agent must be 'family:name' (e.g. 'muse:Harbor') — the family "
                           "that wrote the row and the name it recorded for itself")
    return a


def _agent_for(entry, d):
    """The author tag for a read/settle row (#228): the entry's own
    `agent` wins; otherwise the recorded setup's `agent` — the name
    the agent recorded for itself at setup (the Muse memory
    template's identity block is the first named source). Absent
    both, the row carries no field and grades as unattributed;
    absence is never an error, so pre-tag books read back unchanged."""
    a = entry.get("agent")
    if a is None:
        a = (setup(d) or {}).get("agent")
    return None if a is None else _check_agent(a)


def append(entry, path=None):
    """Append one entry. entry["type"] in {setup, read, settle, note, attempt}."""
    d = logbook_dir(path)
    if not isinstance(entry, dict) or "type" not in entry:
        raise LogbookError("entry must be an object with a 'type' (setup | read | settle | note | attempt)")
    if any(k in entry for k in ("written_at", "hash", "prev_hash", "seq")):
        raise LogbookError("the Logbook stamps its own time and hash; remove written_at/hash/prev_hash/seq")
    t = entry["type"]
    rows = _entries(d)
    if t == "setup":
        has_reads = any(r["type"] == "read" for r in rows)
        if has_reads and not entry.get("reason"):
            raise LogbookError("a setup change after the first read needs a 'reason' (sizing changes happen at a review)")
        s = dict(setup(d) or DEFAULT_SETUP)  # a change merges into the current setup
        s.update(entry.get("setup") or {})
        if s.get("agent") is not None:
            _check_agent(s["agent"])
        return _write(d, {"type": "setup", "setup": s, "reason": entry.get("reason")})

    if t == "attempt":
        # A door attempt, journaled as what it is (Joseph's catch on the
        # Captain's fork, 2026-12-06): the row carries the door's answer,
        # so it can only be written after the answer exists, and a
        # refused attempt reads as a refusal — never as an operative
        # open wearing the same form. An attempt without the door's
        # answer is not an attempt record and is refused here.
        if not entry.get("ticker") and not entry.get("round"):
            raise LogbookError("an attempt needs a 'ticker' or a 'round' — the thing attempted")
        status = entry.get("door_status")
        missed = entry.get("stage") == "missed"
        if missed:
            # A round never attempted (the coach's audit, 2026-12-06: the
            # 10:30 PM round had no rows at all). It logs as its own row —
            # silence is not a record — and it carries no door_status,
            # because no door call was ever made.
            if status is not None:
                raise LogbookError("a missed round carries no 'door_status' — no door call was made")
        elif not isinstance(status, int):
            raise LogbookError("an attempt needs 'door_status' — the door's answer, recorded after it returns")
        e = {"type": "attempt", "door_status": status,
             "refused": bool(isinstance(status, int) and status >= 400),
             "missed": missed,
             "ticker": entry.get("ticker"), "round": entry.get("round"),
             "stage": entry.get("stage"), "text": (entry.get("text") or "").strip() or None}
        return _write(d, e)

    if t == "note":
        text = (entry.get("text") or "").strip()
        if not text:
            raise LogbookError("a note needs text")
        e = {"type": "note", "text": text, "ticker": entry.get("ticker")}
        if entry.get("close_time"):
            e["close_time"] = entry["close_time"]
            e["post_settlement"] = _now() >= _parse_ts(entry["close_time"])
        return _write(d, e)

    if t == "read":
        for k in ("ticker", "close_time", "side", "read", "mindset_note"):
            if not entry.get(k):
                raise LogbookError(f"a read needs '{k}'")
        side = entry["side"].lower()
        if side not in SIDES:
            raise LogbookError("side must be over | under | sit_out")
        close = _parse_ts(entry["close_time"])
        if _now() >= close:
            raise LogbookError("refused: the window has closed. A journal written after settlement is a story, "
                               "not a journal. Use a note instead.")
        if not rows or not any(r["type"] == "setup" for r in rows):
            _write(d, {"type": "setup", "setup": dict(DEFAULT_SETUP), "reason": "defaults applied at first read"})
        e = {"type": "read", "ticker": entry["ticker"], "close_time": entry["close_time"], "side": side,
             "read": entry["read"], "mindset_note": entry["mindset_note"],
             "p_over": entry.get("p_over"), "market_p_over": entry.get("market_p_over"),
             "base_rates_used": entry.get("base_rates_used") or [], "ask_source": entry.get("ask_source"),
             "mark": entry.get("mark"), "asset": entry.get("asset")}
        if side != "sit_out":
            if any(r["type"] == "read" and r["ticker"] == e["ticker"] and r["side"] != "sit_out"
                   for r in _entries(d)):
                raise LogbookError("one position per window: this ticker already has an entry")
            if entry.get("entry_ask") is None:
                raise LogbookError("an over/under read needs 'entry_ask' (an ask printed in a post)")
            p = record._price(entry["entry_ask"])
            n = int(entry.get("contracts") or stake_contracts(d, p))
            fx = record.fee(p, n)
            e.update(entry_ask=p, contracts=n, fee_dollars=fx["fee_order_dollars"],
                     slippage_dollars=fx["slippage_dollars"], cost_dollars=fx["all_in_cost_dollars"])
        vn = entry.get("visual_note")
        if vn is not None:
            if not isinstance(vn, str) or not vn.strip():
                raise LogbookError("visual_note must be a non-empty string — the harness's "
                                   "line for no chart is 'no image reached me'")
            e["visual_note"] = vn
        agent = _agent_for(entry, d)
        if agent is not None:
            e["agent"] = agent
        return _echo_ignored(_write(d, e), entry, _READ_KEYS)

    if t == "settle":
        tk = entry.get("ticker")
        outcome = (entry.get("outcome") or "").lower()
        if outcome not in ("over", "under"):
            raise LogbookError("settle needs outcome over | under")
        reads = [r for r in _entries(d) if r["type"] == "read" and r["ticker"] == tk]
        if not reads:
            raise LogbookError("no read on file for this ticker; nothing to settle")
        if any(r["type"] == "settle" and r["ticker"] == tk for r in rows):
            raise LogbookError("already settled")
        if _now() < _parse_ts(reads[0]["close_time"]):
            raise LogbookError("refused: the window has not closed yet")
        pos = next((r for r in reads if r["side"] != "sit_out"), None)
        pnl = 0.0
        if pos:
            pnl = (pos["contracts"] * 1.0 if pos["side"] == outcome else 0.0) - pos["cost_dollars"]
        e = {"type": "settle", "ticker": tk, "outcome": outcome,
             "settle_source": entry.get("settle_source"), "pnl_dollars": round(pnl, 4)}
        agent = _agent_for(entry, d)
        if agent is not None:
            e["agent"] = agent
        return _echo_ignored(_write(d, e), entry, _SETTLE_KEYS)
    raise LogbookError(f"unknown type {t!r}")



_READ_KEYS = {"ticker", "close_time", "side", "read", "mindset_note", "visual_note",
              "p_over", "market_p_over", "base_rates_used", "ask_source", "mark",
              "asset", "entry_ask", "contracts", "agent"}
_SETTLE_KEYS = {"ticker", "outcome", "settle_source", "agent"}


def _echo_ignored(written, entry, known):
    """Echo caller keys the row builder did not consume (#266): a schema
    mismatch must never pass silently. The written row is unchanged; the
    echo rides the return value only."""
    extra = sorted(k for k in entry if k not in known and k != "type")
    if not extra:
        return written
    out = dict(written)
    out["ignored_keys"] = extra
    return out

def read(path=None, last=50):
    d = logbook_dir(path)
    rows = _entries(d)
    ok, bad = verify_chain(d)
    cst = chain_status(d)
    settles = {r["ticker"]: r for r in rows if r["type"] == "settle"}
    reads = [r for r in rows if r["type"] == "read"]
    pos = [r for r in reads if r["side"] != "sit_out"]
    graded = [r for r in reads if r["ticker"] in settles]
    briers, mbriers = [], []
    for r in graded:
        y = 1.0 if settles[r["ticker"]]["outcome"] == "over" else 0.0
        if r.get("p_over") is not None:
            briers.append((float(r["p_over"]) - y) ** 2)
            if r.get("market_p_over") is not None:
                mbriers.append((float(r["market_p_over"]) - y) ** 2)
    windows = {r["ticker"] for r in reads}
    sat_out = {r["ticker"] for r in reads} - {r["ticker"] for r in pos}
    summary = {
        "logbook_path": str(_file(d).resolve()),
        "chain_ok": ok, "chain_break_at_seq": bad,
        "chain_status": cst["status"],
        "chain_fork_rows": cst["fork_rows"],
        "setup": setup(d) or DEFAULT_SETUP,
        "bankroll_dollars": bankroll(d),
        "windows_read": len(windows), "positions": len(pos), "sit_outs": len(sat_out),
        "settled_windows": len(settles),
        "pnl_dollars": round(sum(s["pnl_dollars"] for s in settles.values()), 4),
        "fees_dollars": round(sum(r.get("fee_dollars", 0) + r.get("slippage_dollars", 0) for r in pos), 4),
        "journal_before_settle": "enforced at write: every read row was stamped before its close_time",
        "brier_self": round(sum(briers) / len(briers), 4) if briers else None,
        "brier_market_same_rows": round(sum(mbriers) / len(mbriers), 4) if mbriers else None,
        "brier_n": len(briers),
        "notes": sum(1 for r in rows if r["type"] == "note"),
        "attempts": sum(1 for r in rows if r["type"] == "attempt"),
        "refused_attempts": sum(1 for r in rows if r["type"] == "attempt" and r.get("refused")),
        "missed_rounds": sum(1 for r in rows if r["type"] == "attempt" and r.get("missed")),
        "small_sample_warning": len(settles) < record.MIN_N,
    }
    # By-author split (#228): only when more than one author is
    # present among read/settle rows, so a single-agent book's
    # summary is byte-identical to a pre-tag book's. Rows without
    # the field count as "unattributed".
    by_author = {}
    for r in rows:
        if r["type"] in ("read", "settle"):
            by_author.setdefault(r.get("agent") or "unattributed", []).append(r)
    # Visual-note coverage (harness §4.7, #266): only when at least one
    # read row carries one, so a pre-#266 book's summary is unchanged.
    vn_count = sum(1 for r in reads if r.get("visual_note"))
    if vn_count:
        summary["reads_with_visual_note"] = vn_count
    if len(by_author) > 1:
        summary["by_author"] = {
            a: {"windows_read": len({r["ticker"] for r in rs if r["type"] == "read"}),
                "positions": sum(1 for r in rs if r["type"] == "read" and r["side"] != "sit_out"),
                "settled_windows": sum(1 for r in rs if r["type"] == "settle"),
                "pnl_dollars": round(sum(r["pnl_dollars"] for r in rs if r["type"] == "settle"), 4)}
            for a, rs in sorted(by_author.items())}
    return {"summary": summary, "entries": rows[-last:] if last else rows}


def journal_note(text, ticker=None, close_time=None, path=None):
    return append({"type": "note", "text": text, "ticker": ticker, "close_time": close_time}, path)
