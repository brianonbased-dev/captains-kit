#!/usr/bin/env python3
"""DRY RUN arm driver for the agent-harness test -- NOT GRADED.

Pre-registration: research/agent-harness-grok-test-prereg-2026-11-22.md
(frozen; this file does not amend it). The pinned rig --
test_runner.py (sha256 751049fb...) and number_audit.py (sha256
c5dbc869...) -- is untouched; this driver is the missing piece in
front of it: it turns archived post rows into each arm's inputs at the
pre-registered marks, calls the arm, and writes the reads in the
runner's interchange format.

What a DRY RUN is, and is not:
  * It exercises the plumbing on pre-sample, pre-freeze archive windows
    (Nov 17-21, 2026; the archive's first row is Nov 18 ~11:00 MST).
  * It never fetches, reads or joins a settlement, computes no P&L,
    no Brier, no hit rate -- nothing about outcomes.
  * It never writes freeze-record.json and refuses to write into a
    directory that has one, so test_runner.py `grade` keeps refusing
    (exit 2) on its output. Every row carries "dry_run": true and
    "graded": false; the output directory carries DRY-RUN-NOT-GRADED.md.
  * It hard-refuses any window starting at or after 2026-11-22 00:00
    MST. Nov 22-29 is reserved for the Nov 30 gates; the real sample
    opens Nov 30. Rows past the cutoff are dropped at load, before
    any window is built.

Inputs per mark (prereg section "Inputs -- post rows only"):
  3min  -> the window's 3min row
  7left -> the window's 3min, 10left and 7left rows
Open rows, the 2left row, corrections and every non-visible field
(edge, action, flags, gates, signals, forecast, shadows, engine_sha,
message ids, settlement) are never shown.

Arms. `stub` (built in) states P(Over) from the row and sits out --
plumbing only. `cmd:<command>` runs an external program once per read
in an empty temp directory with a minimal environment; it receives one
JSON object on stdin and returns one on stdout:
    in : {"dry_run": true, "arm", "mark", "window", "rows": [...],
          "harness": "<AGENT-HARNESS.md text>" | null,
          "entered_earlier": bool}
    out: {"side": "Over"|"Under"|null, "p_over": 0..1,
          "entry": bool, "text": "..."}
The driver sets entry_ask itself from the acting row's printed ask
(the prereg's book: entry at the printed ask) and enforces one entry
per window per arm. Network isolation is the sandbox's job, not this
script's; a real run states how it was isolated.

Kalshi price fields never enter a payload. The asks and the book mid
are Kalshi market prices; under the 2026-12-06 ruling (fmr #730) they
count as AI use of Kalshi data even in internal grading, so they are
stripped from the visible rows, and the driver audits every payload
before an arm sees it -- a payload carrying either field is refused,
fail closed. The arms grade what each post called: its side, its
timing, its reasoning. The driver's own book is not a payload:
entry_ask and market_p_over are still set driver-side from the
archive row, as the prereg's book requires.

Usage:
  python3 agent-harness/dry_run.py --posts POSTS.jsonl --out DIR \\
      [--windows 20] [--start 2026-11-17] [--harness-arm stub|cmd:...] \\
      [--control-arm stub|cmd:...]
"""

import argparse
import hashlib
import json
import os
import shlex
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
MST = timezone(timedelta(hours=-7))  # America/Phoenix, no DST
# 2026-11-22 00:00 MST. Nothing at or after this is ever read.
CUTOFF_TS = int(datetime(2026, 11, 22, tzinfo=MST).timestamp())
DEFAULT_START = "2026-11-17"
DEFAULT_WINDOWS = 20
FIVE = ("open", "3min", "10left", "7left", "2left")
MARKS = {"3min": ("3min",), "7left": ("3min", "10left", "7left")}
VISIBLE = ("ts", "kind", "ticker", "window_start_ts", "window_end_ts",
           "window_label", "line", "spot", "estimate", "p_over",
           "cone", "arrival", "battle", "news", "geometry",
           "art", "favored", "zone", "text", "short_text")
VISIBLE_SUB = {"estimate": ("p_over", "minutes_left", "sd", "sigma_s"),
               "cone": ("sigma_1m_usd", "h5", "h10")}
PINNED = {
    "test_runner.py": "751049fb2c9467eab28e7e7ec8540202aed715ba4d24f51d00452f9ca2e111a7",
    "number_audit.py": "c5dbc869bc26789b620f4138ad90617ca259c8c03cb9a8689ad6241c287a3db4",
}
MARKER = "DRY-RUN-NOT-GRADED.md"
ARM_TIMEOUT_S = 300


class Refused(Exception):
    pass


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_pins():
    """The rig this driver feeds must be the pinned rig."""
    for name, want in PINNED.items():
        got = sha256_file(HERE / name)
        if got != want:
            raise Refused(f"{name} sha256 {got} != pinned {want}; "
                          "a changed rig is a new pre-registration")


def parse_start(s):
    ts = int(datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=MST).timestamp())
    if ts >= CUTOFF_TS:
        raise Refused(f"--start {s} is at or after 2026-11-22 00:00 MST; "
                      "the dry run never touches Nov 22+ windows")
    return ts


def load_rows(posts_path):
    """Archive rows strictly before the cutoff; later rows never load."""
    rows, dropped = [], 0
    for line in Path(posts_path).read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        ws = r.get("window_start_ts")
        if ws is None or float(ws) >= CUTOFF_TS:
            dropped += 1
            continue
        rows.append(r)
    return rows, dropped


def eligible_windows(rows, start_ts, n):
    """First n windows (chronological) with all five posts and a ticker.

    Shape-only: the prereg's 'market settled' clause is NOT checked --
    a dry run fetches no settlements -- so the manifest says so."""
    by = {}
    for r in rows:
        if r.get("kind") == "correction" or not r.get("ticker"):
            continue
        ws = int(float(r["window_start_ts"]))
        if ws < start_ts:
            continue
        key = (ws, r["ticker"])
        by.setdefault(key, {})
        # One row per kind; a duplicate keeps the first archived row.
        by[key].setdefault(r["kind"], r)
    keys = sorted(k for k, kinds in by.items() if all(x in kinds for x in FIVE))
    chosen = keys[:n]
    for ws, _ in chosen:
        assert ws < CUTOFF_TS
    return [(k, by[k]) for k in chosen], len(keys)


def visible(row):
    out = {}
    for k in VISIBLE:
        if k not in row:
            continue
        v = row[k]
        if k in VISIBLE_SUB and isinstance(v, dict):
            v = {s: v[s] for s in VISIBLE_SUB[k] if s in v}
        out[k] = v
    return out


# Kalshi market-price fields: never in a payload (2026-12-06 ruling,
# fmr #730). Stripped by VISIBLE above; audited here as the fail-closed
# backstop -- a payload carrying either, at any depth, is refused
# before an arm sees it.
FORBIDDEN_IN_PAYLOAD = ("asks", "book_mid")


def audit_payload(node, path="payload"):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in FORBIDDEN_IN_PAYLOAD:
                raise Refused(
                    f"Kalshi price field {k!r} present at {path}; "
                    "payloads never carry asks or book_mid (fmr #730)")
            audit_payload(v, f"{path}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            audit_payload(v, f"{path}[{i}]")


def window_id(ws, ticker):
    return f"{ticker}@{ws}"


def stub_arm(payload):
    """Plumbing-only arm: states the row's P(Over), never enters."""
    row = payload["rows"][-1]
    p = row.get("p_over")
    if p is None:
        p = (row.get("estimate") or {}).get("p_over")
    if p is None:
        p = 0.5
    p = min(max(float(p), 0.0), 1.0)
    return {"side": None, "p_over": p, "entry": False,
            "text": f"DRY RUN stub read ({payload['arm']}): sit out."}


def cmd_arm(command):
    argv = shlex.split(command)

    def call(payload):
        with tempfile.TemporaryDirectory(prefix="harness-dry-arm-") as tmp:
            env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                   "HOME": tmp, "HARNESS_DRY_RUN": "1"}
            proc = subprocess.run(argv, input=json.dumps(payload),
                                  capture_output=True, text=True, cwd=tmp,
                                  env=env, timeout=ARM_TIMEOUT_S)
        if proc.returncode != 0:
            raise RuntimeError(f"arm command exited {proc.returncode}: "
                               f"{proc.stderr.strip()[:300]}")
        return json.loads(proc.stdout)
    return call


def make_arm(spec):
    if spec == "stub":
        return stub_arm
    if spec.startswith("cmd:"):
        return cmd_arm(spec[4:])
    raise Refused(f"unknown arm spec {spec!r} (use stub or cmd:<command>)")


def validate(reply):
    side = reply.get("side")
    if side not in ("Over", "Under", None):
        raise ValueError(f"side must be Over, Under or null, got {side!r}")
    p = reply.get("p_over")
    if p is None or not (0.0 <= float(p) <= 1.0):
        raise ValueError(f"p_over must be in [0, 1] at every mark, got {p!r}")
    entry = bool(reply.get("entry"))
    if entry and side is None:
        raise ValueError("an entry needs a side")
    return side, float(p), entry, str(reply.get("text") or "")


def printed_ask(row, side):
    asks = row.get("asks") or {}
    return asks.get("over" if side == "Over" else "under")


def run(posts, out, windows=DEFAULT_WINDOWS, start=DEFAULT_START,
        harness_arm="stub", control_arm="stub", harness_doc=None):
    check_pins()
    start_ts = parse_start(start)
    out = Path(out)
    if (out / "freeze-record.json").exists():
        raise Refused(f"{out} holds a freeze record; a dry run never "
                      "writes beside a real freeze")
    if out.exists() and any(out.iterdir()):
        raise Refused(f"{out} is not empty; use a fresh directory")
    out.mkdir(parents=True, exist_ok=True)

    rows, dropped = load_rows(posts)
    chosen, n_eligible = eligible_windows(rows, start_ts, windows)
    harness_doc = Path(harness_doc or HERE / "AGENT-HARNESS.md")
    harness_text = harness_doc.read_text()
    arms = {"harness": make_arm(harness_arm), "control": make_arm(control_arm)}

    reads, shown = [], []
    for (ws, ticker), kinds in chosen:
        wid = window_id(ws, ticker)
        for k in ("3min", "10left", "7left"):
            shown.append(visible(kinds[k]))
        entered = {"harness": False, "control": False}
        for mark, show in MARKS.items():
            rows_vis = [visible(kinds[k]) for k in show]
            acting_raw = kinds[show[-1]]  # archive row: driver-side book only
            for arm, fn in arms.items():
                payload = {"dry_run": True, "arm": arm, "mark": mark,
                           "window": wid, "rows": rows_vis,
                           "harness": harness_text if arm == "harness" else None,
                           "entered_earlier": entered[arm]}
                audit_payload(payload)
                side, p, entry, text = validate(fn(payload))
                if entered[arm]:
                    entry = False  # one entry per window per arm
                ask = printed_ask(acting_raw, side) if entry else None
                if entry and ask is None:
                    entry = False  # no printed ask, no fill
                entered[arm] = entered[arm] or entry
                row = {"window": wid, "ticker": ticker, "window_start_ts": ws,
                       "arm": arm, "mark": mark, "side": side, "p_over": p,
                       "entry": entry, "text": text,
                       "dry_run": True, "graded": False}
                if entry:
                    row["entry_ask"] = float(ask)
                if acting_raw.get("book_mid") is not None:
                    row["market_p_over"] = acting_raw["book_mid"]
                reads.append(row)

    reads_path = out / "reads.dryrun.jsonl"
    reads_path.write_text("".join(json.dumps(r) + "\n" for r in reads))
    posts_path = out / "posts.dryrun.jsonl"
    posts_path.write_text("".join(json.dumps(r) + "\n" for r in shown))
    first = chosen[0][0][0] if chosen else None
    last = chosen[-1][0][0] if chosen else None
    manifest = {
        "dry_run": True, "graded": False,
        "payload_strip": "Kalshi price fields (asks, book_mid) excluded "
                         "from every arm payload and audited before "
                         "every arm call (2026-12-06 ruling, fmr #730)",
        "note": "DRY RUN -- NOT GRADED. No settlement fetched or joined; "
                "no P&L, Brier or hit rate computed. Not the pre-registered "
                "sample (that opens 2026-11-30 00:00 MST).",
        "posts_source": str(posts), "posts_sha256": sha256_file(posts),
        "harness_doc_sha256": sha256_file(harness_doc),
        "rig_sha256": dict(PINNED),
        "cutoff_window_start_mst": "2026-11-22T00:00-07:00",
        "rows_dropped_at_or_after_cutoff": dropped,
        "start_mst": start, "windows_requested": windows,
        "windows_run": len(chosen), "eligible_shape_windows_available": n_eligible,
        "eligibility": "shape-only: all five posts archived and ticker "
                       "non-null; settlement NOT checked (dry run)",
        "first_window_start_mst": datetime.fromtimestamp(first, MST).isoformat() if first else None,
        "last_window_start_mst": datetime.fromtimestamp(last, MST).isoformat() if last else None,
        "arms": {"harness": harness_arm, "control": control_arm},
        "reads": len(reads),
        "entries": {a: sum(1 for r in reads if r["arm"] == a and r["entry"])
                    for a in ("harness", "control")},
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (out / MARKER).write_text(
        "# DRY RUN -- NOT GRADED\n\n"
        "Plumbing check of the agent-harness arm driver on pre-sample\n"
        "archive windows (before 2026-11-22 00:00 MST). No settlement was\n"
        "fetched or joined and no outcome metric was computed. There is no\n"
        "freeze record here, so `test_runner.py grade` refuses this\n"
        "directory by design. The pre-registered sample opens 2026-11-30.\n")
    return manifest


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--posts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--windows", type=int, default=DEFAULT_WINDOWS)
    ap.add_argument("--start", default=DEFAULT_START)
    ap.add_argument("--harness-arm", default="stub")
    ap.add_argument("--control-arm", default="stub")
    ap.add_argument("--harness-doc", default=None)
    a = ap.parse_args(argv)
    try:
        m = run(a.posts, a.out, a.windows, a.start, a.harness_arm,
                a.control_arm, a.harness_doc)
    except Refused as e:
        print(f"REFUSED: {e}")
        return 2
    print("DRY RUN -- NOT GRADED")
    print(f"windows {m['windows_run']} ({m['first_window_start_mst']} .. "
          f"{m['last_window_start_mst']}), reads {m['reads']}, "
          f"entries {m['entries']}")
    print(f"wrote {a.out}/reads.dryrun.jsonl, posts.dryrun.jsonl, "
          f"manifest.json, {MARKER} (no freeze record)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
