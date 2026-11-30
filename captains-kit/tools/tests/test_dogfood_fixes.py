"""Fault tests for the 2026-11-23 cold-dogfood findings #229-#233.

Each test is the grading line from its issue: the exact input that
misbehaved, and the output shape the issue promised instead.
"""
import hashlib
import json
from datetime import datetime, timezone

import pytest
from captains_kit import audit, freshness, market, record


# ---- #229: flip labels the grid's asset, never the wrong asked asset

def test_flip_output_names_measured_asset_not_asked():
    r = record.flip_lookup(3, 0.30)
    assert "asset_asked" not in r
    assert r["asset_measured"] == "ETH"
    assert r["rate_pct"] == 0.7 and r["n"] == 2301  # the ETH answer, unchanged


def test_flip_eth_question_has_no_btc_framing():
    r = record.flip_lookup(3, 0.30, "ETH")
    assert "btc_warning" not in r and "asked_asset_note" not in r


def test_flip_btc_question_gets_the_note_and_labeled_cross_check():
    r = record.flip_lookup(3, 0.30, "BTC")
    assert "ETH" in r["asked_asset_note"]
    assert r["btc_warning"]  # the grid's own note, kept
    assert "btc_3min_cross_check_pct" in r  # BTC only as the labeled comparison


# ---- #230: fee boundary prices answer instead of dying

def test_fee_1_cent_equals_fee_001_dollars():
    assert record.fee(1) == record.fee(0.01)


def test_fee_100_returns_the_trap_arithmetic():
    r = record.fee(100)
    assert r["price_cents"] == 100.0 and r["payout_multiple"] == 1.0
    assert r["fee_trap"] is True and r["trap_note"]
    assert r["all_in_cost_dollars"] > 1.0 and r["net_if_wins_dollars"] < 0


def test_fee_refusals_state_the_dual_unit_rule():
    for bad in (0, 101, -5, 150):
        with pytest.raises(ValueError) as e:
            record.fee(bad)
        assert "whole cents 1-100" in str(e.value), bad


def test_fee_fractional_cents_still_work():
    assert record.fee(40.5)["price_cents"] == 40.5
    assert record.fee(99)["fee_trap"] is True


# ---- #231: audit states its scope and lists unsourceable counts

def test_audit_carries_its_scope():
    r = audit.number_audit("the rate is 0.7% here")
    assert "NOT a claim verification" in r["scope"]


def test_audit_invented_claim_counts_land_in_unchecked():
    r = audit.number_audit("we lose 37% of rounds (913 of 2,467) on this tape")
    vals = {u["value"] for u in r["unchecked"]}
    assert 913.0 in vals and 2467.0 in vals


def test_audit_real_post_counts_split_sourced_from_unsourced():
    r = audit.number_audit("flip risk 0.7% (n=2,301) over 1,940 rounds")
    vals = {u["value"] for u in r["unchecked"]}
    assert 1940.0 in vals       # no kit source carries it: listed
    assert 2301.0 not in vals   # the flip grid carries it: sourced
    assert r["pass"] is True    # the sourced percentages still pass


# ---- #232: conditions at a boundary explains itself

def _fake_closed(url, timeout=10):
    if "kalshi" in url and "series_ticker" in url:
        return {"markets": [{"ticker": "KXBTC15M-26DEC011215-15", "open_time": "2026-12-01T17:00:00Z",
                             "close_time": "2026-12-01T17:15:00Z", "floor_strike": 60000.0,
                             "yes_ask_dollars": "0.9950", "no_ask_dollars": "0.0100",
                             "status": "closed", "result": ""}]}
    if url.endswith("/ticker"):
        return {"price": "60300.0"}
    if "candles" in url:
        ep = int(datetime(2026, 12, 1, 17, tzinfo=timezone.utc).timestamp())
        return [[ep, 59990, 60010, 60000.0, 60005, 1]]
    raise AssertionError(url)


def test_conditions_closed_window_says_so_with_nulls_and_reasons():
    c = market.conditions("BTC", get=_fake_closed,
                          now=datetime(2026, 12, 1, 17, 15, 20, tzinfo=timezone.utc))
    assert "closed" in c["window_state"]
    assert c["flip_lookup"]["rate_pct"] is None and "closed" in c["flip_lookup"]["reason"]
    assert c["line_lookup"]["hold_pct"] is None and "closed" in c["line_lookup"]["reason"]


def test_line_lookup_before_first_row_explains_its_nulls():
    r = record.line_lookup(13.33, 0.15)
    assert r["hold_pct"] is None
    assert r["row_note"] and "earliest row" in r["row_note"]


# ---- #233: a copied kit can name and verify itself

@pytest.fixture
def copy_kit(tmp_path, monkeypatch):
    kit = tmp_path / "kit"
    data = kit / "core" / "data"
    data.mkdir(parents=True)
    (data / "fees.json").write_text(json.dumps({"fee_rate": 0.07}))
    monkeypatch.setattr(record, "KIT_ROOT", kit)
    monkeypatch.setattr(record, "DATA_DIR", data)
    monkeypatch.delenv("CKIT_REPO", raising=False)
    return kit, data


def test_copy_stamps_and_verifies_from_its_source_file(copy_kit):
    kit, data = copy_kit
    freshness.write_source(kit_commit="abc1234", head="def5678")
    kb = freshness.kit_build()
    assert kb["kit_commit"] == "abc1234" and ".kit-source" in kb["source"]
    stamp = freshness.write_stamp()  # no repo anywhere: reads .kit-source
    assert stamp["kit_commit"] == "abc1234"
    c = freshness.check()
    assert c["status"] == "pass" and "manifest" in c["repo"]
    assert all(r["state"] == "fresh" for r in c["results"])


def test_copy_check_fails_on_a_tampered_data_file(copy_kit):
    kit, data = copy_kit
    freshness.write_source(kit_commit="abc1234", head="def5678")
    (data / "fees.json").write_text(json.dumps({"fee_rate": 0.99}))
    c = freshness.check()
    assert c["status"] == "fail"
    assert c["stale"] and c["stale"][0]["data_file"] == "fees.json"
