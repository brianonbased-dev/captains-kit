"""The marker game's mark tool — paper only, no screen, structured data.

Step 2 of the marker game build (issue #462), reconciled 2026-12-03 to
Step 1's record (issue #461, `mark_record.py`): **one record shape.**
This tool writes through `mark_record.MarkStore` and nothing else — the
hash-chained `mark_record.jsonl` is the only file, the store's rows are
the only rows. (The tool's first landing, PR #562, wrote its own
`marks.jsonl` shape for one day; that shape is superseded and is neither
written nor read here. Two shapes on main was the defect; this is the
fix.)

What this layer adds over the store is the kit tool's discipline, at
write time, in the same shape:

- **Journal before settle, enforced at the tool.** A placement requires
  the seat's journal row for the round to already be in the record, and
  requires the mark's exit line and mindset note. (The store carries
  them; the grader ungrades a mark that lacks them. The tool refuses
  earlier, so a seat learns at the write, not at the grade.) A move
  requires its mindset note, carried in the move row's `note`.
- **The replay clock is the door's, never the seat's.** The store stamps
  from its clock; the tool builds that clock from `CKIT_REPLAY_TS`
  (epoch seconds), set by the replay harness to the tape second the
  seat was shown. An entry carrying a store field (server_ts, clock,
  seq, prev_hash, hash) is refused whole. Live marks wait for Step 3's
  door and its server stamp.
- **Reads are fenced to the requesting seat's own record** (Joseph's
  ruling: each seat shows only its own record). `read` requires the
  seat; an unsettled round answers sealed with that seat's own counts
  only — never another seat's marks, counts, or contents — and a
  settled round returns that seat's marks alone, through the store's
  `read_own`. The house grader is the one reader of every seat, and it
  does not read through this tool.

Rounds' settles come from `rounds.jsonl` beside the record
({round_id, settled, settle_price}) — the archive's settles, supplied to
the store's read; the tool never settles a round itself.

Writes go to the mark record only: no trades, no channel posts, nothing
drawn on any shared surface. Marks are information, not instructions.
"""
import json
import os
from pathlib import Path

from . import mark_record
from .mark_record import MarkError, MarkHidden, MarkStore, ReplayClock

__all__ = ["append", "read", "MarkError", "MarkHidden", "marks_dir"]

_STORE_KEYS = ("server_ts", "clock", "seq", "prev_hash", "hash")


def marks_dir(path=None):
    d = Path(path or os.environ.get("CKIT_MARKS_DIR") or "./marks").expanduser()
    d.mkdir(parents=True, exist_ok=True)
    return d


def _store(path):
    raw = os.environ.get("CKIT_REPLAY_TS")
    clock = ReplayClock(float(raw)) if raw not in (None, "") else ReplayClock()
    return MarkStore(marks_dir(path), clock)


def _settles(d):
    p = d / "rounds.jsonl"
    if not p.exists():
        return {}
    out = {}
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            if r.get("settled"):
                out[r["round_id"]] = r.get("settle_price")
    return out


def _text(entry, key, what):
    v = entry.get(key)
    if not isinstance(v, str) or not v.strip():
        raise MarkError(f"{what} needs '{key}' — journal before settle is built into the record, not bolted on")
    return v.strip()


def append(entry, path=None):
    """Append one entry through the Step 1 store.

    entry["kind"] in {journal, place, move}:
      journal: {round_id, seat, text}
      place:   {round_id, seat, source, price, exit_line, mindset_note, note?, ts?}
      move:    {mark_id, seat, price, mindset_note, ts?}
    """
    if not isinstance(entry, dict) or "kind" not in entry:
        raise MarkError("entry must be an object with a 'kind' (journal | place | move)")
    if any(k in entry for k in _STORE_KEYS):
        raise MarkError("the store stamps and chains its own rows; a caller-supplied store field "
                        "(server_ts/clock/seq/prev_hash/hash) is refused whole")
    store = _store(path)
    kind = entry["kind"]
    if kind == "journal":
        return store.journal(entry.get("round_id"), entry.get("seat"),
                             _text(entry, "text", "a journal entry"))
    if kind == "place":
        rid, seat = entry.get("round_id"), entry.get("seat")
        exit_line = _text(entry, "exit_line", "a placement")
        mindset = _text(entry, "mindset_note", "a placement")
        _, journals = mark_record.assemble(store.rows())
        if (rid, seat) not in journals:
            raise MarkError("refused: no journal entry for this seat and round is in the record yet — "
                            "journal before settle is the discipline; write kind=journal first")
        return store.place(rid, seat, entry.get("price"), entry.get("source"),
                           exit_line=exit_line, mindset_note=mindset,
                           note=entry.get("note"), ts=entry.get("ts"))
    if kind == "move":
        mindset = _text(entry, "mindset_note", "a move")
        return store.move(entry.get("mark_id"), entry.get("seat"), entry.get("price"),
                          note=mindset, ts=entry.get("ts"))
    raise MarkError("kind must be journal | place | move")


def read(round_id=None, seat=None, path=None):
    """Read the mark record, fenced to the requesting seat's own record.

    Unsettled rounds answer sealed with the seat's own counts only.
    Settled rounds return the seat's own marks in full, via the store.
    """
    if not seat:
        raise MarkError("a read names its seat — the record is own-record-only, "
                        "and there is no unseated read")
    d = marks_dir(path)
    store = _store(path)
    settles = _settles(d)
    rows = store.rows()
    if round_id is not None:
        mark_record.parse_round(round_id)
        own = [r for r in rows if r.get("round_id") == round_id and r.get("seat") == seat]
        if settles.get(round_id) is None:
            return {"round_id": round_id, "seat": seat, "sealed": True,
                    "marks": sum(1 for r in own if r.get("type") == "place"),
                    "moves": sum(1 for r in own if r.get("type") == "move"),
                    "note": "marks are hidden until the round settles — your own counts only"}
        return {"round_id": round_id, "seat": seat, "sealed": False,
                "settle_price": settles[round_id],
                "marks": store.read_own(seat, round_id, settles)}
    out = []
    for rid in sorted({r["round_id"] for r in rows if r.get("seat") == seat}):
        own = [r for r in rows if r.get("round_id") == rid and r.get("seat") == seat]
        out.append({"round_id": rid, "settled": settles.get(rid) is not None,
                    "marks": sum(1 for r in own if r.get("type") == "place"),
                    "moves": sum(1 for r in own if r.get("type") == "move")})
    return {"seat": seat, "rounds": out,
            "note": "your own record only — unsettled rounds are sealed (counts only); "
                    "a settled round's marks read in full by round_id"}
