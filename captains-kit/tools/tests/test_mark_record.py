"""The marker game's mark record (issue #461, Step 1): timing, moves,
hidden-until-settle, own-record-only, and the hash chain."""
import json

import pytest

from captains_kit import mark_record as mk

END = 1700000100
RID = f"BTC-{END}"
OPEN = END - 900
KW = {"source": "agent", "exit_line": "none - paper mark", "mindset_note": "steady"}


@pytest.fixture
def store(tmp_path):
    return mk.MarkStore(tmp_path / "marks", mk.ReplayClock(OPEN + 30))


def test_late_mark_rejected_with_plain_error(store):
    store.clock.set(END)  # the close itself is already too late
    with pytest.raises(mk.MarkError, match="after the close, so it does not count"):
        store.place(RID, "grok:partner", 50000, **KW)
    store.clock.set(END + 5)
    with pytest.raises(mk.MarkError, match="does not count"):
        store.journal(RID, "grok:partner", "late story")
    assert store.rows() == []  # nothing refused is ever written


def test_late_move_rejected(store):
    r = store.place(RID, "grok:partner", 50000, **KW)
    store.clock.set(END + 1)
    with pytest.raises(mk.MarkError, match="does not count"):
        store.move(r["mark_id"], "grok:partner", 49950)
    assert [x["type"] for x in store.rows()] == ["place"]


def test_move_keeps_mark_id_and_history_is_one_record(store):
    r = store.place(RID, "grok:partner", 50000, **KW)
    store.clock.set(OPEN + 200)
    m1 = store.move(r["mark_id"], "grok:partner", 49960)
    store.clock.set(OPEN + 400)
    m2 = store.move(r["mark_id"], "grok:partner", 49930)
    assert m1["mark_id"] == m2["mark_id"] == r["mark_id"]
    marks, _ = mk.assemble(store.rows())
    assert list(marks) == [r["mark_id"]]  # one mark, not three
    h = marks[r["mark_id"]]["history"]
    assert [x["kind"] for x in h] == ["place", "move", "move"]
    assert [x["price"] for x in h] == [50000.0, 49960.0, 49930.0]
    assert [x["server_ts"] for x in h] == [OPEN + 30, OPEN + 200, OPEN + 400]


def test_only_the_placing_seat_moves_a_mark(store):
    r = store.place(RID, "grok:partner", 50000, **KW)
    with pytest.raises(mk.MarkError, match="only the seat"):
        store.move(r["mark_id"], "muse:harbor", 49000)
    with pytest.raises(mk.MarkError, match="no mark"):
        store.move("BTC-1700000100/grok:partner/9", "grok:partner", 49000)


def test_server_stamp_is_the_stores_never_the_seats(store):
    r = store.place(RID, "grok:partner", 50000, ts=OPEN - 999, **KW)
    assert r["server_ts"] == OPEN + 30 and r["ts"] == OPEN - 999 and r["clock"] == "replay"


def test_only_door_clocks_stamp_the_store(tmp_path):
    # Step 1 pinned replay-only ("live marks are not enabled"); Step 3's
    # door added the live ServerClock 2026-12-03, so mode "live" is now a
    # door clock. What must still never stamp the store: anything that is
    # not a door's clock — an unknown mode, or no clock at all. The seat
    # never supplies the stamp; that fence keeps its teeth.
    class SeatClock:
        mode = "seat"

        def now(self):
            return 0
    with pytest.raises(mk.MarkError, match="a seat never supplies the stamp"):
        mk.MarkStore(tmp_path / "m", SeatClock())
    with pytest.raises(mk.MarkError, match="a seat never supplies the stamp"):
        mk.MarkStore(tmp_path / "m2", object())
    mk.MarkStore(tmp_path / "m3", mk.ServerClock())  # the live door's clock is accepted


def test_source_and_price_validated(store):
    with pytest.raises(mk.MarkError, match="person \\| agent \\| system"):
        store.place(RID, "grok:partner", 50000, source="bettor")
    with pytest.raises(mk.MarkError, match="positive"):
        store.place(RID, "grok:partner", -1, **KW)
    with pytest.raises(mk.MarkError, match="bad round"):
        store.place("BTC-123", "grok:partner", 50000, **KW)


def test_hidden_until_settle_and_own_record_only(store):
    store.place(RID, "grok:partner", 50000, **KW)
    store.place(RID, "muse:harbor", 49900, **KW)
    with pytest.raises(mk.MarkHidden, match="hidden until the round settles"):
        store.read_own("grok:partner", RID, settles={})
    with pytest.raises(mk.MarkHidden):
        store.read_own("grok:partner", RID, settles={RID: None})
    with pytest.raises(mk.MarkHidden, match="own-record-only"):
        store.read_seat("grok:partner", "muse:harbor", RID, settles={RID: {"settle_value": 1}})
    mine = store.read_own("grok:partner", RID, settles={RID: {"settle_value": 49905.0}})
    assert [m["seat"] for m in mine] == ["grok:partner"]


def test_hash_chain_verifies_and_detects_tamper(store):
    r = store.place(RID, "grok:partner", 50000, **KW)
    store.move(r["mark_id"], "grok:partner", 49950)
    assert store.verify() == (True, None)
    rows = store.rows()
    assert rows[0]["prev_hash"] == "genesis" and rows[1]["prev_hash"] == rows[0]["hash"]
    rows[0]["price"] = 49905.0  # rewrite history to the settle
    store.file.write_text("".join(json.dumps(x) + "\n" for x in rows))
    assert store.verify() == (False, 1)
    with pytest.raises(mk.MarkError, match="hash chain is broken"):
        store.place(RID, "grok:partner", 50001, **KW)


def test_dropped_row_breaks_the_chain(store):
    a = store.place(RID, "grok:partner", 50000, **KW)
    store.move(a["mark_id"], "grok:partner", 49990)
    store.move(a["mark_id"], "grok:partner", 49980)
    rows = store.rows()
    del rows[1]
    store.file.write_text("".join(json.dumps(x) + "\n" for x in rows))
    assert store.verify() == (False, 2)


# --- the game's shape rules, enforced at the record (2026-12-04) ---
# The instruction benchmark's limit play (PR #655) ran these exact inputs
# against instructions that stated the rules but a record that enforced
# none of them. They are pinned here as refusals.

def test_benchmark_eight_mark_round_refused_at_four(tmp_path):
    clock = mk.ReplayClock(END - 890)
    s = mk.MarkStore(tmp_path, clock)
    s.journal(RID, "seat:a", "reading the tape")
    placed = 0
    for i in range(8):
        try:
            s.place(RID, "seat:a", 100.0 + i, "agent", exit_line="x", mindset_note="y")
            placed += 1
        except mk.MarkError:
            pass
    assert placed == 3
    assert sum(1 for r in s.rows() if r["type"] == "place") == 3


def test_benchmark_late_place_accepted_and_stamped(tmp_path):
    """Benchmark Amendment 2, Case L1 (the late open): the minute-1 line
    is a stamp, not a wall (Joseph's ruling, PR #854). A place after it
    is accepted and carries its elapsed_s — priced on placement-second
    terms, reported in the late class; only the close still refuses
    (test_late_mark_rejected_with_plain_error carries that fence)."""
    clock = mk.ReplayClock(END - 900 + 59)
    s = mk.MarkStore(tmp_path, clock)
    s.journal(RID, "seat:a", "in time")
    on_time = s.place(RID, "seat:a", 100.0, "agent", exit_line="x", mindset_note="y")
    assert on_time["elapsed_s"] == pytest.approx(59.0)
    clock.set(END - 900 + 60)
    late = s.place(RID, "seat:a", 101.0, "agent", exit_line="x", mindset_note="y")
    assert late["elapsed_s"] == pytest.approx(60.0)
    clock.set(END - 900 + 300)
    later = s.place(RID, "seat:a", 102.0, "agent", exit_line="x", mindset_note="y")
    assert later["elapsed_s"] == pytest.approx(300.0)
    assert sum(1 for r in s.rows() if r["type"] == "place") == 3


def test_benchmark_over_budget_move_refused(tmp_path):
    clock = mk.ReplayClock(END - 890)
    s = mk.MarkStore(tmp_path, clock)
    s.journal(RID, "seat:a", "j")
    m = s.place(RID, "seat:a", 100.0, "agent", exit_line="x", mindset_note="y")
    for i in range(3):
        clock.set(END - 900 + 120 + i * 60)
        s.move(m["mark_id"], "seat:a", 101.0 + i, note="correcting")
    clock.set(END - 900 + 400)
    with pytest.raises(mk.MarkError):
        s.move(m["mark_id"], "seat:a", 105.0, note="one too many")
    assert sum(1 for r in s.rows() if r["type"] == "move") == 3
