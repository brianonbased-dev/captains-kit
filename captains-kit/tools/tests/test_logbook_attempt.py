"""The attempt entry: a refused door attempt writes itself as a refusal.

Joseph's catch on the fork (2026-12-06): Dogfood Captain's logbook
carried a door=422 row in the same form as an operative open note, so
telling the operative row from the refused one took a human gloss.
The attempt type carries the door's answer on its face: it can only
be written after the answer exists (door_status is required), and a
refused attempt reads as a refusal everywhere the record is read.
"""
import pytest

from captains_kit import logbook

ROUND = "BTC-1796621400"


@pytest.fixture
def lb(tmp_path, monkeypatch):
    monkeypatch.setenv("CKIT_FAKE_NOW", "2026-12-07T05:15:00Z")
    return str(tmp_path / "lb")


def test_attempt_needs_the_doors_answer(lb):
    with pytest.raises(logbook.LogbookError, match="door_status"):
        logbook.append({"type": "attempt", "round": ROUND, "stage": "open"}, lb)


def test_attempt_needs_a_round_or_ticker(lb):
    with pytest.raises(logbook.LogbookError):
        logbook.append({"type": "attempt", "door_status": 200, "stage": "open"}, lb)


def test_refused_attempt_reads_as_a_refusal(lb):
    e = logbook.append({"type": "attempt", "round": ROUND, "stage": "open",
                        "door_status": 422, "text": "marker-game open"}, lb)
    assert e["refused"] is True
    s = logbook.read(lb)["summary"]
    assert s["attempts"] == 1 and s["refused_attempts"] == 1
    assert s["windows_read"] == 0 and s["positions"] == 0  # not an operative read


def test_accepted_attempt_is_not_a_refusal(lb):
    e = logbook.append({"type": "attempt", "round": ROUND, "stage": "open",
                        "door_status": 200, "text": "marker-game open"}, lb)
    assert e["refused"] is False
    s = logbook.read(lb)["summary"]
    assert s["attempts"] == 1 and s["refused_attempts"] == 0


def test_missed_round_logs_as_its_own_row(lb):
    e = logbook.append({"type": "attempt", "round": "BTC-1796622300",
                        "stage": "missed", "text": "no wake; round unplayed"}, lb)
    assert e["missed"] is True and e["refused"] is False and e["door_status"] is None
    s = logbook.read(lb)["summary"]
    assert s["attempts"] == 1 and s["missed_rounds"] == 1 and s["refused_attempts"] == 0


def test_missed_round_carries_no_door_status(lb):
    with pytest.raises(logbook.LogbookError, match="missed"):
        logbook.append({"type": "attempt", "round": "BTC-1796622300",
                        "stage": "missed", "door_status": 200}, lb)
