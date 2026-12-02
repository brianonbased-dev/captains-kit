"""Rates the engine retired from print stay in the record, labeled, and never pass as quotable.

STRONG 3min 93.3% (n=104) was retired from print on 2026-11-21 by PR #107 (issue #99,
commit 81bd437; calls/poster/art.py:188, 229-233). The Nov 25 re-score decides its
final handling (research/rescore-blast-radius-2026-11-22.md row A5).
"""
import json
import subprocess
import sys
from pathlib import Path

from captains_kit import audit, record

TOOLS = Path(__file__).resolve().parents[1]
LABEL = "retired from print on Nov 21; the channel no longer quotes it"


def _strong3():
    return [t for t in record.load("tier_rates")["tiers"] if t["tier"] == "STRONG" and t["slot"] == "3min"][0]


def test_row_kept_not_rescored_and_cited():
    r = _strong3()
    assert r["rate_pct"] == 93.3 and r["n"] == 104  # the record is kept as is
    ret = r["retired_from_print"]
    assert ret["date"] == "2026-11-21"
    assert ret["label"] == LABEL
    for cite in ("#107", "#99", "81bd437", "calls/poster/art.py"):
        assert cite in ret["source"], cite
    assert "rescore-blast-radius-2026-11-22.md" in ret["final_handling"]


def test_retirement_source_is_a_cited_data_source():
    paths = {s["path"]: s for s in record.load("tier_rates")["source"]}
    assert paths["calls/poster/art.py"]["file_commit"] == "81bd437"
    assert "research/rescore-blast-radius-2026-11-22.md" in paths


def test_retired_rows_are_the_recorded_set():
    rows = record.retired_rows()
    assert [(f, r["tier"], r["slot"]) for f, r in rows] == [
        ("tier_rates.json", "STRONG", "7left"),
        ("tier_rates.json", "STRONG", "3min"),
        ("tier_rates.json", "LEADS", "pooled"),
    ]


def test_lookup_carries_visible_label_and_is_not_quotable():
    out = record.tier_lookup("STRONG", "3min")
    assert out["n_rows"] == 1
    row = out["tiers"][0]
    assert list(row)[0] == "label" and row["label"] == LABEL
    assert row["retired"] is True and row["quotable"] is False
    seven = record.tier_lookup("STRONG", "7left")["tiers"][0]
    assert seven["retired"] is False and seven["quotable"] is True and "label" not in seven
    assert record.quotable(_strong3()) is False


def test_cli_tier_prints_the_label():
    p = subprocess.run([sys.executable, "-m", "captains_kit", "tier", "STRONG", "3min"],
                       capture_output=True, text=True, cwd=str(TOOLS))
    assert p.returncode == 0 and LABEL in p.stdout


def test_audit_flags_retired_rate_and_n_not_traceable_ok():
    for draft in ("STRONG at 3min has held 93.3% of the time.",
                  "Thin but real: n=104 at the 3-min mark.",
                  "The old 93.3 figure at 3min."):
        r = audit.number_audit(draft)
        assert r["pass"] is False, draft
        assert r["unmatched"] == [], draft  # it IS in the data -- so it must surface as retired
        assert r["retired"] and all(x["label"] == LABEL and not x["labeled"] for x in r["retired"]), draft
        assert all("81bd437" in x["source"] for x in r["retired"])


def test_audit_still_passes_live_rates_and_labeled_record_lines():
    assert audit.number_audit("STRONG 7left 95.4% (n=151); OVER/UNDER 7left 93.2%.")["pass"]
    r = audit.number_audit("STRONG 3min 93.3% (n=104) was retired from print on Nov 21.")
    assert r["pass"] and len(r["retired"]) == 2 and all(x["labeled"] for x in r["retired"])
    assert audit.number_audit("193.3% and 93.35%")["retired"] == []


def test_audit_flags_superseded_strong_and_leads_citations():
    for draft in ("STRONG 7left 96.8% (n=1,266) is our strongest read.",
                  "LEADS held 86% (526 posts across 237 rounds)."):
        r = audit.number_audit(draft)
        assert r["pass"] is False, draft
        assert r["unmatched"] == [], draft  # in the data as retired record
        assert r["retired"] and all(not x["labeled"] for x in r["retired"]), draft
    r = audit.number_audit("The old STRONG citation (96.8%, n=1,266) was retired from print on Dec 1.")
    assert r["pass"] and r["retired"] and all(x["labeled"] for x in r["retired"])


def test_audit_cli_exits_nonzero_on_retired():
    p = subprocess.run([sys.executable, "-m", "captains_kit", "audit", "-"], input="STRONG 3min 93.3%\n",
                       capture_output=True, text=True, cwd=str(TOOLS))
    assert p.returncode == 1 and json.loads(p.stdout)["retired"]


def test_reference_docs_label_the_row():
    core = TOOLS.parent / "core" / "reference"
    tbl = [l for l in (core / "tiers-with-caveats.md").read_text(encoding="utf-8").splitlines() if l.startswith("| STRONG, 3min")][0]
    assert "Retired from print on Nov 21; the channel no longer quotes it" in tbl and "#107" in tbl
    assert "Nov 25 re-score" in tbl
    assert "STRONG at 3min" in (core / "what-we-dont-know.md").read_text(encoding="utf-8")
