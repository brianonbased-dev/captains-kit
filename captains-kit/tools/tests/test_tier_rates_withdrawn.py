"""Every tier rate is withdrawn (the house's ruling, 2026-12-17).

The kit's tier rates were graded on outside venue data the house no longer
uses. The ruling took them out of every quotable surface: the data file,
the reference pages, the harness and the repository front page. Each tier
reads "not yet measured on the house basis" until it is re-measured on the
house tape. Fault-first: each assertion here fails on the tree before the
withdrawal (a figure in tier_rates.json, a figure in a page, a draft that
quotes one passing the audit).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from captains_kit import audit, record

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent          # captains-kit/
REPO = ROOT.parent
STATUS = "not yet measured on the house basis"

# The withdrawn figures, as they were printed. A figure that also stands in
# a kit page for a different measure is exempt only in the exact phrase
# named in OTHER_MEASURES (each one checked to be a non-tier figure); any
# other occurrence still fails.
WITHDRAWN = ["95.4%", "96.8%", "93.3%", "90.3%", "93.2%", "76.3%", "82.5%", "88.8%",
             "95.8%", "86%", "144/151", "144 of 151", "1,266", "2,847", "n=4,000", "~57%",
             "[90.5, 97.8]", "224 / 365 / 304 / 571"]
OTHER_MEASURES = [
    # The split-rule regrade's resample share (mindset-discipline.md), not the
    # withdrawn OVER/UNDER 3min tier rate that also read 90.3%.
    "90.3% of resamples fall below 0",
]


def _quotable_texts():
    roots = [ROOT, REPO / "agent-harness"]
    out = []
    for r in roots:
        if not r.exists():
            continue
        for p in r.rglob("*"):
            if not p.is_file() or p.suffix not in {".md", ".json", ".txt"}:
                continue
            rel = p.relative_to(REPO).as_posix()
            if "/tools/" in f"/{rel}" or "gate1-evidence" in rel or rel.endswith("BUILD-NOTES.md"):
                continue
            out.append((rel, p.read_text(encoding="utf-8", errors="replace")))
    readme = REPO / "README.md"
    if (REPO / "captains-kit" / "ONBOARDING.md").exists() and readme.exists() and (REPO / "agent-harness").exists() \
            and not (REPO / "calls").exists():
        out.append(("README.md", readme.read_text(encoding="utf-8")))   # the public edition's front page
    return out


def test_data_file_carries_no_rate():
    d = record.load("tier_rates")
    assert d["status"] == STATUS
    assert d["tiers"], "the tier names stay listed"
    for t in d["tiers"]:
        assert t["rate_pct"] is None and t["n"] is None, t
        assert t["status"] == STATUS, t
        assert "retired_from_print" not in t and "ci95" not in t and "hits" not in t, t
    raw = (ROOT / "core" / "data" / "tier_rates.json").read_text(encoding="utf-8")
    for fig in WITHDRAWN:
        assert fig not in raw, fig


def test_lookup_says_not_measured_and_is_never_quotable():
    for tier, slot in (("STRONG", "7left"), ("STRONG", "3min"), ("LEADS", "2left"), ("MIXED", None)):
        out = record.tier_lookup(tier, slot)
        assert out["n_rows"] >= 1, (tier, slot)
        for row in out["tiers"]:
            assert row["quotable"] is False and row["status"] == STATUS, row


def test_cli_tier_prints_the_status():
    p = subprocess.run([sys.executable, "-m", "captains_kit", "tier", "STRONG", "7left"],
                       capture_output=True, text=True, cwd=str(TOOLS))
    assert p.returncode == 0 and STATUS in p.stdout
    assert "95.4" not in p.stdout


def test_no_quotable_surface_prints_a_withdrawn_figure():
    hits = []
    for rel, text in _quotable_texts():
        for phrase in OTHER_MEASURES:
            text = text.replace(phrase, "")
        for fig in WITHDRAWN:
            if fig in text:
                hits.append(f"{rel}: {fig}")
    assert hits == [], "withdrawn tier figure still printed:\n" + "\n".join(hits)


def test_reference_page_lists_every_tier_as_not_measured():
    t = (ROOT / "core" / "reference" / "tiers-with-caveats.md").read_text(encoding="utf-8")
    rows = [l for l in t.splitlines() if l.startswith("| ") and not l.startswith("| Glance") and not l.startswith("|---")]
    assert len(rows) == 4 and all(STATUS in r for r in rows), rows
    assert "no measured lean" in t


def test_audit_fails_a_draft_that_quotes_a_withdrawn_rate():
    for draft in ("STRONG 7left 95.4% (n=151) is our strongest read.",
                  "STRONG at 3min has held 93.3% of the time.",
                  "LEADS held 86% (526 posts across 237 rounds).",
                  "STRONG 96.8% (n=1,266).",
                  "OVER/UNDER 7left 93.2%.",
                  "LEADS at 2 left held 95.8%."):
        r = audit.number_audit(draft)
        assert r["pass"] is False, draft
