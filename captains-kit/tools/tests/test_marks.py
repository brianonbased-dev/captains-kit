"""Step 2 reconciled to Step 1 (issues #462/#461, 2026-12-03): the tool
writes the ONE record shape — mark_record's hash-chained rows — and its
reads are fenced to the requesting seat's own record. These tests pin
both, plus the tool's write-time discipline (journal gate, deadline,
no caller-supplied store fields)."""
import json
from pathlib import Path

import pytest

from captains_kit import mark_record, marks

END = 1796277600
RID = f"BTC-{END}"
BEFORE = str(END - 870)  # the tape second the seat was shown — inside the commit window (open+30)


@pytest.fixture
def mk(tmp_path, monkeypatch):
    monkeypatch.setenv("CKIT_REPLAY_TS", BEFORE)
    return str(tmp_path / "marks")


def _journal(seat="captain-1", **kw):
    e = {"kind": "journal", "round_id": RID, "seat": seat,
         "text": "pre-settle: the lean and the tape agree"}
    e.update(kw)
    return e


def _place(seat="captain-1", **kw):
    e = {"kind": "place", "round_id": RID, "seat": seat, "source": "agent",
         "price": 60300.0, "exit_line": "a 1m close back through the line ends it",
         "mindset_note": "calm"}
    e.update(kw)
    return e


def _settle(mk, price=60250.0):
    (Path(mk) / "rounds.jsonl").write_text(
        json.dumps({"round_id": RID, "settled": True, "settle_price": price}) + "\n",
        encoding="utf-8")


def test_place_writes_the_step1_shape_and_only_that_file(mk):
    marks.append(_journal(), mk)
    rec = marks.append(_place(), mk)
    d = Path(mk)
    assert (d / "mark_record.jsonl").exists()
    assert not (d / "marks.jsonl").exists()  # the superseded shape is not written
    rows = mark_record.read_rows(mk)
    ok, bad = mark_record.verify_rows(rows)
    assert ok and bad is None  # the hash chain verifies under Step 1's own check
    assert rec["mark_id"] == f"{RID}/captain-1/1"
    assert rec["clock"] == "replay" and rec["server_ts"] == END - 870
    assert rec["exit_line"] and rec["mindset_note"]


def test_journal_gate_place_needs_journal_exit_line_and_mindset(mk):
    with pytest.raises(marks.MarkError, match="no journal entry"):
        marks.append(_place(), mk)
    marks.append(_journal(), mk)
    with pytest.raises(marks.MarkError, match="exit_line"):
        marks.append(_place(exit_line=""), mk)
    with pytest.raises(marks.MarkError, match="mindset_note"):
        marks.append(_place(mindset_note=" "), mk)
    assert marks.append(_place(), mk)["price"] == 60300.0


def test_deadline_refused_at_close_for_journal_place_and_move(mk, monkeypatch):
    marks.append(_journal(), mk)
    rec = marks.append(_place(), mk)
    monkeypatch.setenv("CKIT_REPLAY_TS", str(END))
    with pytest.raises(marks.MarkError, match="closed at"):
        marks.append(_journal(), mk)
    with pytest.raises(marks.MarkError, match="closed at"):
        marks.append(_place(), mk)
    with pytest.raises(marks.MarkError, match="closed at"):
        marks.append({"kind": "move", "mark_id": rec["mark_id"], "seat": "captain-1",
                      "price": 1.0, "mindset_note": "late"}, mk)


def test_caller_cannot_supply_store_fields(mk):
    marks.append(_journal(), mk)
    for k in ("server_ts", "seq", "hash"):
        with pytest.raises(marks.MarkError, match="refused whole"):
            marks.append(_place(**{k: 1}), mk)


def test_unset_replay_clock_refuses(mk, monkeypatch):
    monkeypatch.delenv("CKIT_REPLAY_TS")
    with pytest.raises(marks.MarkError, match="replay clock has not been set"):
        marks.append(_journal(), mk)


def test_move_keeps_the_mark_and_only_its_seat_can_move_it(mk):
    marks.append(_journal(), mk)
    marks.append(_journal("captain-2"), mk)
    rec = marks.append(_place(), mk)
    with pytest.raises(marks.MarkError, match="only the seat that placed"):
        marks.append({"kind": "move", "mark_id": rec["mark_id"], "seat": "captain-2",
                      "price": 60280.0, "mindset_note": "not mine to move"}, mk)
    marks.append({"kind": "move", "mark_id": rec["mark_id"], "seat": "captain-1",
                  "price": 60280.0, "mindset_note": "the tape crossed; correcting"}, mk)
    assembled, _ = mark_record.assemble(mark_record.read_rows(mk))
    hist = assembled[rec["mark_id"]]["history"]
    assert [h["kind"] for h in hist] == ["place", "move"]
    assert hist[1]["note"] == "the tape crossed; correcting"


def test_read_is_fenced_to_the_requesting_seats_own_record(mk):
    marks.append(_journal("captain-1"), mk)
    marks.append(_journal("captain-2"), mk)
    a = marks.append(_place("captain-1", price=60300.0), mk)
    b = marks.append(_place("captain-2", price=59100.0), mk)
    _settle(mk)
    ra = marks.read(RID, seat="captain-1", path=mk)
    assert ra["sealed"] is False
    assert [m["mark_id"] for m in ra["marks"]] == [a["mark_id"]]
    assert "59100" not in json.dumps(ra) and b["mark_id"] not in json.dumps(ra)
    rb = marks.read(RID, seat="captain-2", path=mk)
    assert [m["mark_id"] for m in rb["marks"]] == [b["mark_id"]]
    assert marks.read(RID, seat="captain-3", path=mk)["marks"] == []


def test_sealed_read_shows_only_the_requesting_seats_own_counts(mk):
    marks.append(_journal("captain-1"), mk)
    marks.append(_journal("captain-2"), mk)
    marks.append(_place("captain-1"), mk)
    marks.append(_place("captain-2"), mk)
    marks.append(_place("captain-2", price=59100.0), mk)
    sealed = marks.read(RID, seat="captain-1", path=mk)
    assert sealed["sealed"] is True and sealed["marks"] == 1  # not 3: captain-2's stay invisible
    assert "60300" not in json.dumps(sealed) and "59100" not in json.dumps(sealed)


def test_read_requires_a_seat(mk):
    with pytest.raises(marks.MarkError, match="own-record-only"):
        marks.read(RID, path=mk)


def test_store_accepts_the_live_server_clock(tmp_path):
    """The Step 3 door's hunk (2026-12-03): MarkStore takes a ServerClock,
    stamps rows 'live' from the server's wall time, and the deadline rule
    — the anti-postdiction hook — binds exactly as it does in replay."""
    import time

    from captains_kit.mark_record import MarkStore, ServerClock
    store = MarkStore(str(tmp_path / "live"), ServerClock())
    end = (int(time.time()) // 900 + 2) * 900  # a window end in the future
    rid = f"BTC-{end}"
    store.journal(rid, "captain-1", "live round, journaling first")
    before = time.time()
    rec = store.place(rid, "captain-1", 60300.0, "agent",
                      exit_line="a 1m close back through the line ends it",
                      mindset_note="calm")
    assert rec["clock"] == "live"
    assert before - 1 <= rec["server_ts"] <= time.time() + 1
    ok, bad = mark_record.verify_rows(store.rows())
    assert ok and bad is None


def test_live_store_refuses_a_closed_round_and_a_seat_clock(tmp_path):
    import time

    from captains_kit.mark_record import MarkStore, ServerClock
    store = MarkStore(str(tmp_path / "live"), ServerClock())
    past = (int(time.time()) // 900 - 1) * 900  # a window end already past
    with pytest.raises(marks.MarkError, match="closed at"):
        store.journal(f"BTC-{past}", "captain-1", "too late")

    class SeatClock:
        mode = "seat"

        def now(self):
            return 0.0

    with pytest.raises(marks.MarkError, match="a seat never supplies the stamp"):
        MarkStore(str(tmp_path / "other"), SeatClock())
    with pytest.raises(marks.MarkError, match="a seat never supplies the stamp"):
        MarkStore(str(tmp_path / "other2"), object())


def test_registry_round_trip_is_fenced(mk):
    from captains_kit import api
    api.call("mark_append", {"entry": _journal(), "marks_dir": mk})
    api.call("mark_append", {"entry": _place(), "marks_dir": mk})
    sealed = api.call("mark_read", {"round_id": RID, "seat": "captain-1", "marks_dir": mk})
    assert sealed["sealed"] is True and sealed["marks"] == 1
    with pytest.raises(Exception):
        api.call("mark_read", {"round_id": RID, "marks_dir": mk})
