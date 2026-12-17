"""The retired-from-print mechanism, after the 2026-12-17 withdrawal.

Until 2026-12-17, three venue-era tier rows sat in tier_rates.json as retired
record (STRONG 3min, the threshold-only STRONG 7left, pooled LEADS). The house
then withdrew every tier rate (test_tier_rates_withdrawn.py), so no row in the
shipped core/data is retired now. The mechanism stays for any row retired
later: a row marked retired_from_print is never quotable, comes back labeled,
and the audit flags it in a draft unless the draft says it was retired. It is
exercised here on a synthetic copy of the data folder, never on shipped data.
"""
import json
import shutil

from captains_kit import audit, record

LABEL = "retired from print on Nov 21; the channel no longer quotes it"


def test_shipped_data_has_no_retired_row():
    assert record.retired_rows() == []


def _synthetic(tmp_path, monkeypatch):
    d = tmp_path / "data"
    shutil.copytree(record.DATA_DIR, d)
    t = json.loads((d / "tier_rates.json").read_text(encoding="utf-8"))
    t["tiers"].append({"tier": "TESTTIER", "slot": "9left", "rate_pct": 81.7, "n": 333,
                       "retired_from_print": {"date": "2026-11-21", "label": LABEL,
                                              "source": "synthetic fixture"}})
    (d / "tier_rates.json").write_text(json.dumps(t), encoding="utf-8")
    monkeypatch.setattr(record, "DATA_DIR", d)


def test_retired_row_is_labeled_and_never_quotable(tmp_path, monkeypatch):
    _synthetic(tmp_path, monkeypatch)
    assert [(f, r["tier"]) for f, r in record.retired_rows()] == [("tier_rates.json", "TESTTIER")]
    row = record.tier_lookup("TESTTIER", "9left")["tiers"][0]
    assert list(row)[0] == "label" and row["label"] == LABEL
    assert row["retired"] is True and row["quotable"] is False


def test_audit_flags_a_retired_rate_unless_the_draft_says_so(tmp_path, monkeypatch):
    _synthetic(tmp_path, monkeypatch)
    r = audit.number_audit("TESTTIER at 9left has held 81.7% of the time.")
    assert r["pass"] is False and r["retired"] and not any(x["labeled"] for x in r["retired"])
    r = audit.number_audit("TESTTIER 81.7% was retired from print on Nov 21.")
    assert r["pass"] and r["retired"] and all(x["labeled"] for x in r["retired"])
