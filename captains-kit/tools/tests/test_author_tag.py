"""Fault tests for #228: the Logbook author tag.

The grading fixture from the issue: a two-author interleaved book
splits cleanly in logbook-read and the chain still verifies; a
pre-change book (no agent anywhere) reads back byte-identical
summaries — no by_author key, no new fields.
"""
import pytest
from captains_kit import logbook

CLOSE = "2026-12-01T17:15:00Z"
CLOSE2 = "2026-12-01T17:30:00Z"


@pytest.fixture
def lb(tmp_path, monkeypatch):
    monkeypatch.setenv("CKIT_FAKE_NOW", "2026-12-01T17:08:00Z")
    return str(tmp_path / "lb")


def _read(ticker, close, **kw):
    e = {"type": "read", "ticker": ticker, "close_time": close, "side": "over",
         "read": "a read", "mindset_note": "calm", "entry_ask": 62,
         "p_over": 0.7, "market_p_over": 0.62}
    e.update(kw)
    return e


def test_setup_agent_stamps_reads_and_settles(lb, monkeypatch):
    logbook.append({"type": "setup", "setup": {"agent": "muse:Harbor"}}, lb)
    r = logbook.append(_read("KXBTC15M-26DEC011215-15", CLOSE), lb)
    assert r["agent"] == "muse:Harbor"
    monkeypatch.setenv("CKIT_FAKE_NOW", "2026-12-01T17:16:00Z")
    s = logbook.append({"type": "settle", "ticker": "KXBTC15M-26DEC011215-15", "outcome": "over"}, lb)
    assert s["agent"] == "muse:Harbor"


def test_row_agent_overrides_setup_agent(lb):
    logbook.append({"type": "setup", "setup": {"agent": "muse:Harbor"}}, lb)
    r = logbook.append(_read("KXBTC15M-26DEC011215-15", CLOSE, agent="grok-bot:Grok"), lb)
    assert r["agent"] == "grok-bot:Grok"


def test_two_author_book_splits_and_chain_verifies(lb, monkeypatch):
    logbook.append({"type": "setup", "setup": {"agent": "muse:Harbor"}}, lb)
    logbook.append(_read("KXBTC15M-26DEC011215-15", CLOSE), lb)
    logbook.append(_read("KXBTC15M-26DEC011230-30", CLOSE2, agent="grok-bot:Grok", side="sit_out",
                         entry_ask=None), lb)
    monkeypatch.setenv("CKIT_FAKE_NOW", "2026-12-01T17:31:00Z")
    logbook.append({"type": "settle", "ticker": "KXBTC15M-26DEC011215-15", "outcome": "over"}, lb)
    logbook.append({"type": "settle", "ticker": "KXBTC15M-26DEC011230-30", "outcome": "under",
                    "agent": "grok-bot:Grok"}, lb)
    out = logbook.read(lb)
    assert out["summary"]["chain_ok"] is True
    split = out["summary"]["by_author"]
    assert split["muse:Harbor"]["windows_read"] == 1
    assert split["muse:Harbor"]["positions"] == 1
    assert split["muse:Harbor"]["settled_windows"] == 1
    assert split["grok-bot:Grok"]["windows_read"] == 1
    assert split["grok-bot:Grok"]["positions"] == 0  # the sit-out is not a position
    assert split["grok-bot:Grok"]["settled_windows"] == 1


def test_pre_change_book_summary_is_unchanged(lb, monkeypatch):
    logbook.append(_read("KXBTC15M-26DEC011215-15", CLOSE), lb)
    monkeypatch.setenv("CKIT_FAKE_NOW", "2026-12-01T17:16:00Z")
    logbook.append({"type": "settle", "ticker": "KXBTC15M-26DEC011215-15", "outcome": "over"}, lb)
    out = logbook.read(lb)
    assert "by_author" not in out["summary"]
    assert all("agent" not in e for e in out["entries"])


def test_malformed_agent_is_refused_with_the_form(lb):
    with pytest.raises(logbook.LogbookError) as e:
        logbook.append({"type": "setup", "setup": {"agent": "Harbor"}}, lb)
    assert "family:name" in str(e.value)
    logbook.append({"type": "setup", "setup": {"agent": "muse:Harbor"}}, lb)
    with pytest.raises(logbook.LogbookError):
        logbook.append(_read("KXBTC15M-26DEC011215-15", CLOSE, agent=":noname"), lb)
