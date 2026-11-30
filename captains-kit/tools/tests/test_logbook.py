import json
import pytest
from captains_kit import logbook

CLOSE = "2026-12-01T17:15:00Z"


@pytest.fixture
def lb(tmp_path, monkeypatch):
    monkeypatch.setenv("CKIT_FAKE_NOW", "2026-12-01T17:08:00Z")
    return str(tmp_path / "lb")


def _read(**kw):
    e = {"type": "read", "ticker": "KXBTC15M-26DEC011215-15", "close_time": CLOSE, "side": "over",
         "read": "7left, +0.3% from open, flip grid 5-row 2.8% (n=2,049)", "mindset_note": "calm", "entry_ask": 62, "p_over": 0.7, "market_p_over": 0.62}
    e.update(kw)
    return e


def test_defaults_are_parameters_and_stake_is_1pct_of_current(lb):
    e = logbook.append(_read(), lb)
    s = logbook.read(lb)["summary"]["setup"]
    assert s["paper_bankroll_dollars"] == 1000.0 and s["stake_fraction_of_current_bankroll"] == 0.01
    assert "PARAMETERS" in s["_label"]
    assert e["contracts"] == 16  # floor(10 / 0.62)


def test_read_refused_after_close(lb, monkeypatch):
    monkeypatch.setenv("CKIT_FAKE_NOW", "2026-12-01T17:15:00Z")
    with pytest.raises(logbook.LogbookError, match="story"):
        logbook.append(_read(), lb)


def test_caller_cannot_supply_timestamp(lb):
    with pytest.raises(logbook.LogbookError):
        logbook.append(_read(written_at="2026-12-01T17:00:00Z"), lb)


def test_one_position_per_window_but_sitouts_ok(lb):
    logbook.append(_read(), lb)
    logbook.append(_read(side="sit_out", entry_ask=None), lb)
    with pytest.raises(logbook.LogbookError, match="one position"):
        logbook.append(_read(side="under"), lb)


def test_read_requires_mindset_note(lb):
    with pytest.raises(logbook.LogbookError, match="mindset_note"):
        logbook.append(_read(mindset_note=""), lb)


def test_settle_rules_and_pnl_with_fees(lb, monkeypatch):
    logbook.append(_read(), lb)
    with pytest.raises(logbook.LogbookError, match="not closed"):
        logbook.append({"type": "settle", "ticker": "KXBTC15M-26DEC011215-15", "outcome": "over"}, lb)
    monkeypatch.setenv("CKIT_FAKE_NOW", "2026-12-01T17:16:00Z")
    s = logbook.append({"type": "settle", "ticker": "KXBTC15M-26DEC011215-15", "outcome": "over"}, lb)
    # 16 x $1 - (16*0.62 + fee ceil(0.07*16*.62*.38*100)/100 = 0.27 + 0.16 slip)
    assert s["pnl_dollars"] == round(16 - (9.92 + 0.27 + 0.16), 4)
    r = logbook.read(lb)["summary"]
    assert r["bankroll_dollars"] == round(1000 + s["pnl_dollars"], 4)
    assert r["brier_self"] == round((0.7 - 1) ** 2, 4) and r["brier_market_same_rows"] == round((0.62 - 1) ** 2, 4)
    assert r["small_sample_warning"]
    with pytest.raises(logbook.LogbookError, match="already"):
        logbook.append({"type": "settle", "ticker": "KXBTC15M-26DEC011215-15", "outcome": "over"}, lb)


def test_sit_out_settles_to_zero(lb, monkeypatch):
    logbook.append(_read(side="sit_out", entry_ask=None), lb)
    monkeypatch.setenv("CKIT_FAKE_NOW", "2026-12-01T17:20:00Z")
    assert logbook.append({"type": "settle", "ticker": "KXBTC15M-26DEC011215-15", "outcome": "under"}, lb)["pnl_dollars"] == 0


def test_hash_chain_detects_edits(lb):
    logbook.append(_read(), lb)
    logbook.journal_note("wanted to chase the spike", lb and None, None, lb)
    assert logbook.read(lb)["summary"]["chain_ok"]
    f = logbook.logbook_dir(lb) / "logbook.jsonl"
    rows = f.read_text().splitlines()
    r = json.loads(rows[1]); r["mindset_note"] = "rewritten later"; rows[1] = json.dumps(r)
    f.write_text("\n".join(rows) + "\n")
    s = logbook.read(lb)["summary"]
    assert not s["chain_ok"] and s["chain_break_at_seq"] == 2


def test_note_after_close_is_marked_story(lb, monkeypatch):
    monkeypatch.setenv("CKIT_FAKE_NOW", "2026-12-01T17:30:00Z")
    e = logbook.journal_note("felt sure", "T", CLOSE, lb)
    assert e["post_settlement"] is True


def test_setup_change_after_reads_needs_reason(lb):
    logbook.append(_read(), lb)
    with pytest.raises(logbook.LogbookError, match="reason"):
        logbook.append({"type": "setup", "setup": {"stake_fraction_of_current_bankroll": 0.02}}, lb)
    logbook.append({"type": "setup", "setup": {"stake_fraction_of_current_bankroll": 0.005}, "reason": "50-window review"}, lb)
