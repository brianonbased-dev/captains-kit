"""#266: the harness §7.3 visual note must have a home in the kit.

Before this fix, logbook.append() built a read row from a fixed field
list, so a visual_note was silently dropped while the caller saw
success. These tests pin: the note persists, absence keeps the old row
shape, an empty note is refused with the harness's own line named, and
unknown keys are echoed back as ignored_keys instead of vanishing.
"""
import pytest
from captains_kit import logbook

CLOSE = "2026-12-01T17:15:00Z"


@pytest.fixture
def lb(tmp_path, monkeypatch):
    monkeypatch.setenv("CKIT_FAKE_NOW", "2026-12-01T17:08:00Z")
    return str(tmp_path / "lb")


def _read(**kw):
    e = {"type": "read", "ticker": "KXBTC15M-26DEC011215-15", "close_time": CLOSE,
         "side": "sit_out", "read": "7left, on the line, dead sit",
         "mindset_note": "calm"}
    e.update(kw)
    return e


def test_visual_note_is_written_to_the_row(lb):
    e = logbook.append(_read(visual_note="channel mid-range; lenses split"), lb)
    assert e["visual_note"] == "channel mid-range; lenses split"
    rows = logbook.read(lb)["entries"]
    written = [r for r in rows if r["type"] == "read"]
    assert written[0]["visual_note"] == "channel mid-range; lenses split"


def test_no_visual_note_keeps_the_old_row_shape(lb):
    e = logbook.append(_read(), lb)
    assert "visual_note" not in e
    assert "ignored_keys" not in e


def test_text_only_line_is_a_valid_note(lb):
    e = logbook.append(_read(visual_note="no image reached me"), lb)
    assert e["visual_note"] == "no image reached me"


def test_empty_visual_note_is_refused(lb):
    with pytest.raises(logbook.LogbookError, match="no image reached me"):
        logbook.append(_read(visual_note="  "), lb)


def test_unknown_keys_are_echoed_never_dropped_silently(lb):
    e = logbook.append(_read(visual_note="x", bogus_field=1), lb)
    assert e["ignored_keys"] == ["bogus_field"]
    assert "bogus_field" not in logbook.read(lb)["entries"][-1]


def test_summary_counts_visual_notes_only_when_present(lb):
    logbook.append(_read(), lb)
    assert "reads_with_visual_note" not in logbook.read(lb)["summary"]
    logbook.append(_read(ticker="KXBTC15M-26DEC011230-30",
                         close_time="2026-12-01T17:30:00Z",
                         visual_note="no image reached me"), lb)
    s = logbook.read(lb)["summary"]
    assert s["reads_with_visual_note"] == 1
    assert s["chain_ok"] is True
