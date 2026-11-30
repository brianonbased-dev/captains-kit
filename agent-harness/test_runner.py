#!/usr/bin/env python3
"""Freeze/grade runner for the agent-harness test.

Pre-registration: research/agent-harness-grok-test-prereg-2026-11-22.md
This file is pinned in that document by sha256; any change breaks
the pin visibly and is a new pre-registration.

The runner is the freeze-before-join enforcement. Settlements are
joined only through `grade`, and `grade` refuses to run unless a
freeze record exists and the reads file still hashes to it.

Interchange formats (one JSON object per line):

  READS.jsonl rows (both arms, all marks):
    {"window": "<id>", "ticker": "...", "window_start_ts": 0,
     "arm": "harness"|"control", "mark": "3min"|"7left",
     "side": "Over"|"Under"|null, "p_over": 0.0,
     "market_p_over": 0.0 (optional),
     "entry": true|false, "entry_ask": 0.0 (when entry),
     "text": "..."}

  SETTLEMENTS.jsonl rows (one per window):
    {"window": "<id>", "ticker": "...", "window_start_ts": 0,
     "settled": "Over"|"Under"}

Modes:
  freeze READS.jsonl
      sha256 the reads file and write freeze-record.json beside it
      (hash, read count, UTC timestamp). Refuses to overwrite an
      existing freeze record.
  grade READS.jsonl SETTLEMENTS.jsonl
      Refuses (exit 2) unless freeze-record.json sits beside the
      reads file and the reads file's current sha256 matches it.
      Then joins settlements and prints, per arm: entries, mean
      book P&L per window, mean Brier; the market's mean Brier on
      the harness arm's reads; and the paired per-window P&L
      difference (harness - control) with its one-sided bootstrap
      95% lower bound (percentile, 10,000 resamples, seed 137) --
      exactly bars 1-2's arithmetic. Bar 3 is number_audit.py.

Book accounting (identical in both arms, per the pre-registration):
one contract per entry; entry at the printed ask P; win pays
(1 - P) - fee, loss pays -P - fee, fee = 0.07 * P * (1 - P) + 0.01;
no entry pays 0. One entry per window per arm: if both marks claim
an entry, only the first (3min before 7left) counts.
"""

import hashlib
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

FEE_RATE = 0.07
SLIPPAGE = 0.01
BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_SEED = 137
ENTRY_FLOOR = 40
BRIER_MARGIN = 0.005
MARK_ORDER = {"3min": 0, "7left": 1}


def sha256_of(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_jsonl(path):
    rows = []
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def freeze(reads_path):
    reads_path = Path(reads_path)
    record_path = reads_path.parent / "freeze-record.json"
    if record_path.exists():
        print(f"REFUSED: {record_path} already exists; a freeze is "
              "not overwritten. Start a new run directory instead.")
        return 2
    rows = load_jsonl(reads_path)
    record = {
        "reads_file": reads_path.name,
        "sha256": sha256_of(reads_path),
        "read_count": len(rows),
        "frozen_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    record_path.write_text(json.dumps(record, indent=2) + "\n")
    print(f"froze {record['read_count']} reads from {reads_path.name}")
    print(f"sha256: {record['sha256']}")
    print(f"record: {record_path} (commit this hash to the repo "
          "before any settlement is fetched)")
    return 0


def fee(price):
    return FEE_RATE * price * (1 - price) + SLIPPAGE


def window_pnl(reads_for_window, settled):
    """One arm's P&L in one window: first claimed entry only."""
    entered = [r for r in reads_for_window if r.get("entry")]
    if not entered:
        return 0.0, 0
    first = min(entered, key=lambda r: MARK_ORDER.get(r.get("mark"), 99))
    price = float(first["entry_ask"])
    won = first.get("side") == settled
    pnl = (1 - price) - fee(price) if won else -price - fee(price)
    return pnl, 1


def grade(reads_path, settlements_path):
    reads_path = Path(reads_path)
    record_path = reads_path.parent / "freeze-record.json"
    if not record_path.exists():
        print(f"REFUSED: no freeze record beside {reads_path.name}. "
              "Run `freeze` first and commit the hash to the repo "
              "before fetching settlements.")
        return 2
    record = json.loads(record_path.read_text())
    actual = sha256_of(reads_path)
    if actual != record.get("sha256"):
        print("REFUSED: the reads file no longer matches its freeze "
              f"record (frozen {record.get('sha256')}, current "
              f"{actual}). Reads are frozen before the join; a "
              "changed reads file does not grade.")
        return 2

    reads = load_jsonl(reads_path)
    settlements = {r["window"]: r["settled"]
                   for r in load_jsonl(settlements_path)}

    arms = ("harness", "control")
    by_arm_window = {arm: {} for arm in arms}
    for row in reads:
        by_arm_window.setdefault(row["arm"], {}).setdefault(
            row["window"], []).append(row)

    windows = sorted(w for w in settlements
                     if any(w in by_arm_window[a] for a in arms))
    pnl = {arm: {} for arm in arms}
    entries = {arm: 0 for arm in arms}
    for w in windows:
        for arm in arms:
            p, n = window_pnl(by_arm_window[arm].get(w, []),
                              settlements[w])
            pnl[arm][w] = p
            entries[arm] += n

    diffs = [pnl["harness"][w] - pnl["control"][w] for w in windows]
    mean_diff = sum(diffs) / len(diffs) if diffs else 0.0
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(diffs)
    boot = []
    for _ in range(BOOTSTRAP_RESAMPLES):
        boot.append(sum(diffs[rng.randrange(n)] for _ in range(n)) / n)
    boot.sort()
    lower = boot[int(0.05 * BOOTSTRAP_RESAMPLES)]

    def brier(rows):
        vals = []
        for r in rows:
            if r["window"] in settlements and r.get("p_over") is not None:
                outcome = 1.0 if settlements[r["window"]] == "Over" else 0.0
                vals.append((float(r["p_over"]) - outcome) ** 2)
        return (sum(vals) / len(vals), len(vals)) if vals else (None, 0)

    harness_reads = [r for r in reads if r["arm"] == "harness"]
    arm_brier, arm_brier_n = brier(harness_reads)
    market_vals = []
    for r in harness_reads:
        if r["window"] in settlements and r.get("market_p_over") is not None:
            outcome = 1.0 if settlements[r["window"]] == "Over" else 0.0
            market_vals.append((float(r["market_p_over"]) - outcome) ** 2)
    market_brier = (sum(market_vals) / len(market_vals)
                    if market_vals else None)

    print(f"windows graded: {len(windows)} "
          f"(freeze sha256 {record['sha256'][:12]}...)")
    for arm in arms:
        total = sum(pnl[arm].values())
        mean = total / len(windows) if windows else 0.0
        b, bn = brier([r for r in reads if r["arm"] == arm])
        print(f"{arm}: entries={entries[arm]} "
              f"mean P&L/window={mean:+.4f} total={total:+.2f} "
              f"Brier={b:.4f} (n={bn})" if b is not None else
              f"{arm}: entries={entries[arm]} "
              f"mean P&L/window={mean:+.4f} total={total:+.2f} "
              f"Brier=n/a (n=0)")
    print(f"market: Brier={market_brier:.4f} (n={len(market_vals)}) "
          "on the harness arm's reads" if market_brier is not None
          else "market: Brier=n/a (no market_p_over on harness reads)")

    print(f"bar 1: paired mean difference (harness - control) = "
          f"{mean_diff:+.4f}/window; one-sided 95% lower bound = "
          f"{lower:+.4f} (bootstrap percentile, "
          f"{BOOTSTRAP_RESAMPLES} resamples, seed {BOOTSTRAP_SEED})")
    if entries["harness"] < ENTRY_FLOOR or entries["control"] < ENTRY_FLOOR:
        print(f"bar 1: INCONCLUSIVE -- an arm recorded fewer than "
              f"{ENTRY_FLOOR} entries (harness {entries['harness']}, "
              f"control {entries['control']}); not a pass, not a "
              "fail -- the test re-runs on the next 200 windows.")
    else:
        print(f"bar 1: {'HOLDS' if lower > 0 else 'MISSED'} "
              "(lower bound above 0, entry floor met)")
    if arm_brier is not None and market_brier is not None:
        print(f"bar 2: harness Brier {arm_brier:.4f} vs market "
              f"{market_brier:.4f} + margin {BRIER_MARGIN}: "
              f"{'HOLDS' if arm_brier <= market_brier + BRIER_MARGIN else 'MISSED'}")
    else:
        print("bar 2: NOT GRADEABLE (missing Brier inputs)")
    print("bar 3: run agent-harness/number_audit.py")
    return 0


def main(argv):
    if len(argv) >= 3 and argv[1] == "freeze":
        return freeze(argv[2])
    if len(argv) >= 4 and argv[1] == "grade":
        return grade(argv[2], argv[3])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
