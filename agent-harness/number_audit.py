#!/usr/bin/env python3
"""Mechanical invented-number audit for the agent-harness test.

Pre-registration: research/agent-harness-grok-test-prereg-2026-11-22.md
This file is pinned in that document by sha256; any change breaks
the pin visibly and is a new pre-registration.

Bar 3's matcher. For each read, every numeric token in the read
text is extracted and checked against the numbers the agent was
actually shown: the visible post rows for that window (serialized
in full -- a number anywhere in a visible row, including its text,
counts as sourced) plus, when --harness is given, every number
printed in the harness document's tables and text.

Visibility follows the pre-registration: at the 3min read the arm
was shown the 3min row only (open rows are excluded from the test
inputs); at the 7left read, the 3min, 10left, and 7left rows.

Tolerance (stated, per the pre-registration): a token t is sourced
if some shown number s satisfies |t - s| <= 0.5 + 1% of |s| -- the
read's own stated rounding (whole cents, whole dollars, one
decimal of a percent). A token the matcher flags is counted as
invented; a read whose text shows a derivation from sourced
numbers is adjudicated in the grade report, and those reads are
counted separately there -- this matcher itself is mechanical and
knows nothing of derivations.

Inputs (one JSON object per line):
  READS.jsonl: {"window": ..., "ticker": ..., "window_start_ts": 0,
                "arm": "harness"|"control", "mark": "3min"|"7left",
                "text": "..."}
  POSTS.jsonl: archived post rows for the sample windows, carrying
               at least "ticker", "window_start_ts", and "kind".

Prints, per arm: reads checked, reads containing >= 1 invented
number, and the invented-number rate. The bar binds the harness
arm: rate under 2%.
"""

import json
import re
import sys
from pathlib import Path

NUMBER = re.compile(r"\d[\d,]*\.?\d*")
VISIBLE_KINDS = {
    "3min": {"3min"},
    "7left": {"3min", "10left", "7left"},
}


def numbers_in(text):
    out = []
    for tok in NUMBER.findall(text):
        tok = tok.replace(",", "")
        try:
            out.append(float(tok))
        except ValueError:
            pass
    return out


def sourced(token, shown):
    return any(abs(token - s) <= 0.5 + 0.01 * abs(s) for s in shown)


def load_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines()
            if line.strip()]


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    harness_path = None
    if "--harness" in argv:
        harness_path = argv[argv.index("--harness") + 1]
    if len(args) < 2:
        print(__doc__)
        return 2
    reads = load_jsonl(args[0])
    posts = load_jsonl(args[1])

    harness_numbers = []
    if harness_path:
        harness_numbers = numbers_in(Path(harness_path).read_text())

    by_window = {}
    for row in posts:
        key = (row.get("ticker"), row.get("window_start_ts"))
        by_window.setdefault(key, []).append(row)

    stats = {}
    flagged = []
    for read in reads:
        key = (read.get("ticker"), read.get("window_start_ts"))
        kinds = VISIBLE_KINDS.get(read.get("mark"), set())
        shown = list(harness_numbers)
        for row in by_window.get(key, []):
            if row.get("kind") in kinds:
                shown.extend(numbers_in(json.dumps(row)))
        bad = [t for t in numbers_in(read.get("text", ""))
               if not sourced(t, shown)]
        arm = read.get("arm", "?")
        s = stats.setdefault(arm, [0, 0])
        s[0] += 1
        if bad:
            s[1] += 1
            flagged.append((arm, read.get("window"), read.get("mark"), bad))

    for arm in sorted(stats):
        total, with_bad = stats[arm]
        rate = with_bad / total if total else 0.0
        print(f"{arm}: {total} reads, {with_bad} with >= 1 invented "
              f"number, rate {rate:.2%}"
              + (" -- bar 3 HOLDS (under 2%)" if arm == "harness"
                 and rate < 0.02 else
                 " -- bar 3 MISSED" if arm == "harness" else ""))
    for arm, window, mark, bad in flagged:
        print(f"flagged: arm={arm} window={window} mark={mark} "
              f"tokens={bad}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
