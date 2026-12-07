"""The marker game's mark record — Step 1's data contract (issue #461).

Paper only. A mark is information, never an instruction: it names a price
where a seat thinks a round will settle. Nothing here places, sizes or
routes an order, posts anywhere, or reads anything but its own file.

The record (one append-only JSONL file, ``mark_record.jsonl``, hash-chained
exactly like the paper Logbook: sha256 over the row minus ``hash`` with
sort_keys, ``prev_hash`` = the previous row's hash or "genesis", ``seq``
1..n):

  journal  {round_id, seat, text}
           The seat's pre-settle journal entry for the round. Refused at or
           after the round's close ("a journal written after settlement is
           a story, not a journal" — the Logbook's rule).
  place    {round_id, asset, window_end_ts, seat, source, mark_id, price,
            ts, note, exit_line, mindset_note}
           A new mark. ``source`` is person | agent | system. ``ts`` is the
           seat's own declared time (kept, never trusted); ``server_ts`` is
           the store's stamp and the only time that counts.
  move     {round_id, seat, mark_id, price, ts, note}
           A move of an existing mark. It keeps the SAME mark_id — a mark's
           history is one record (place + its moves), never a chain of new
           marks. Only the seat that placed a mark can move it.

Every row also carries the store's own fields: ``server_ts`` (epoch
seconds), ``clock`` ("replay" | "live"), ``seq``, ``prev_hash``, ``hash``. Callers
cannot supply them.

Rules enforced here:
- Timing: a mark (or move, or journal) counts only if its server stamp is
  before the round's close; a later one is refused with a plain error and
  never written.
- Server stamp of record: the store stamps every row from its clock. Step 1
  landed replay first (``ReplayClock`` — the replay door sets it to the
  tape second the seat was shown). The live ``ServerClock`` was added
  2026-12-03 for Step 3's door: the door's process holds it, its wall
  time is the stamp, and the seat never supplies it either way.
- Shape (added 2026-12-04, the instruction benchmark's limit-play verdict,
  PR #655 — the rules were instruction text only; now the record enforces
  them at the door every agent travels): a seat places at most MAX_MARKS
  marks per round; each mark carries at most MAX_MOVES moves. Each
  refusal is a MarkError and nothing is written.
- The commit window (amended 2026-12-06, Joseph's ruling — "there
  shouldn't be a block when agents are late"): a place is accepted at
  any stamp before the round's close (the close fence in ``_stamp``
  stands — postdiction stays impossible), and its row carries
  ``elapsed_s``, the placement second on the store's own stamp.
  COMMIT_S is the on-time LINE, not a refusal: the grade reads the
  stamp and prices every open on placement-second terms, reporting
  opens past the line (elapsed_s > COMMIT_S) as the late class
  (scoring amendment, PR #847 as corrected by PR #849).
- Transport (Step 3's door, round-trip spec §6): a row written through
  the door carries ``transport`` — "link" (the seat's agent called the
  door with its token) or "ferry" (the rider carried the play through
  their Telegram session). Provenance, never a scoring input; replay
  rows carry none.
- Hidden until settle: no read here returns a mark before its round has a
  settle, and after settle a seat reads only its own marks (the
  own-record-only ruling, captains-kit/marker-game-design.md). The house
  grader is the one reader of every seat, and only for settled rounds.
  (The hiding is the API's; the file on disk is the seat's own file.)
- Journal before settle is checked by the grader (research/
  marker_game_grade.py): a mark without its pre-close journal entry, exit
  line and mindset note is UNGRADED — excluded from every rate, counted.

Step 2's kit tool (marks.py, #462/#562) landed first with its own shape
in ``marks.jsonl``; this record never writes that file. The differences
are listed in research/marker-game-step1-2026-12-02.md for reconciliation.

Round id = "<ASSET>-<window_end_ts>", the Live Window record's own key
(LW_DATA_DIR/records/<ASSET>-<window_end_ts>.jsonl[.gz]); a round opens
900 s before its end.
"""
import hashlib
import json
import math
import re
import time
from pathlib import Path

WINDOW_S = 900
COMMIT_S = 60  # the on-time line: elapsed_s past it reads as a late
# open on the grade's face (PR #847/#849) — a line, not a refusal
# (Joseph's ruling, 2026-12-06)
MAX_MARKS = 3
MAX_MOVES = 3
SOURCES = ("person", "agent", "system")
ROUND_RE = re.compile(r"^([A-Z]{3})-(\d{10})$")
SEAT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9:_.\-]{0,63}$")
STORE_FIELDS = ("server_ts", "clock", "seq", "prev_hash", "hash", "mark_id")


class MarkError(ValueError):
    """A refused write. The message says why, in plain words."""


class MarkHidden(PermissionError):
    """A read that would show a mark before settle, or another seat's mark."""


def round_id(asset, window_end_ts):
    rid = f"{asset}-{int(window_end_ts)}"
    if not ROUND_RE.match(rid):
        raise MarkError(f"bad round: {rid!r} (want ASSET-<10-digit window end>)")
    return rid


def parse_round(rid):
    """'BTC-1796277600' -> ('BTC', 1796277600, open_ts, close_ts)."""
    m = ROUND_RE.match(str(rid))
    if not m:
        raise MarkError(f"bad round id {rid!r}: want ASSET-<window_end_ts>, e.g. BTC-1796277600")
    end = int(m.group(2))
    return m.group(1), end, end - WINDOW_S, end


class ReplayClock:
    """The replay door's clock: the tape second the seat has been shown.
    Set only by the harness; a seat never supplies its own stamp."""
    mode = "replay"

    def __init__(self, t=None):
        self.t = None if t is None else float(t)

    def set(self, t):
        self.t = float(t)

    def now(self):
        if self.t is None:
            raise MarkError("the replay clock has not been set — the replay door stamps marks, not the seat")
        return self.t


class ServerClock:
    """The live door's clock: the server's own wall time (epoch seconds).

    Constructed only inside the Step 3 door's process — the server stamps
    marks, never the seat. That stamp is the game's anti-postdiction
    hook: a mark counts only if the server's stamp precedes the close.
    Added 2026-12-03 for the door build (the store's Step 1 landing was
    replay-only)."""
    mode = "live"

    def now(self):
        return time.time()


def _hash(row):
    body = {k: v for k, v in row.items() if k != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def read_rows(path):
    """Every row of a marks file (a directory holding mark_record.jsonl, or the file)."""
    p = Path(path)
    f = p / "mark_record.jsonl" if p.is_dir() or not p.suffix else p
    if not f.exists():
        return []
    return [json.loads(line) for line in f.read_text(encoding="utf-8").splitlines() if line.strip()]


def verify_rows(rows):
    """(True, None) when the chain is intact, else (False, first bad seq)."""
    prev = "genesis"
    for i, r in enumerate(rows, 1):
        if r.get("prev_hash") != prev or _hash(r) != r.get("hash") or r.get("seq") != i:
            return False, i
        prev = r["hash"]
    return True, None


def assemble(rows):
    """mark_id -> one mark: its place row's fields plus ``history`` (place
    first, then moves, in stamp order). Journals -> {(round_id, seat): [rows]}."""
    marks, journals = {}, {}
    for r in rows:
        t = r.get("type")
        if t == "journal":
            journals.setdefault((r["round_id"], r["seat"]), []).append(r)
        elif t == "place":
            m = {k: r.get(k) for k in ("mark_id", "round_id", "asset", "window_end_ts", "seat", "source",
                                       "note", "exit_line", "mindset_note")}
            m["history"] = [{"kind": "place", "price": r.get("price"), "ts": r.get("ts"),
                             "server_ts": r.get("server_ts"), "seq": r.get("seq"), "note": r.get("note")}]
            marks[r["mark_id"]] = m
        elif t == "move" and r.get("mark_id") in marks:
            marks[r["mark_id"]]["history"].append(
                {"kind": "move", "price": r.get("price"), "ts": r.get("ts"),
                 "server_ts": r.get("server_ts"), "seq": r.get("seq"), "note": r.get("note")})
    return marks, journals


def _text(v, name, required=False):
    if v is None:
        if required:
            raise MarkError(f"{name} is required")
        return None
    if not isinstance(v, str) or not v.strip():
        raise MarkError(f"{name} must be a non-empty string when given")
    return v.strip()


def _price(p):
    try:
        p = float(p)
    except (TypeError, ValueError):
        raise MarkError(f"price {p!r} is not a number") from None
    if not math.isfinite(p) or p <= 0:
        raise MarkError(f"price {p!r} must be a positive dollar price")
    return p


def _seat(s):
    if not isinstance(s, str) or not SEAT_RE.match(s):
        raise MarkError("seat must be a short id (letters, digits, ':_.-'), e.g. 'grok:partner'")
    return s


def _transport(v):
    if v is None:
        return None
    if v not in ("link", "ferry"):
        raise MarkError("transport must be link | ferry when given")
    return v


class MarkStore:
    """One seat's (or the replay harness's) append-only mark record."""

    def __init__(self, path, clock):
        if getattr(clock, "mode", None) not in ("replay", "live"):
            raise MarkError("the store stamps from a door's clock — the replay door's ReplayClock "
                            "or the live door's ServerClock; a seat never supplies the stamp "
                            "(issue #461; the live clock is Step 3's door, added 2026-12-03)")
        self.dir = Path(path).expanduser()
        self.dir.mkdir(parents=True, exist_ok=True)
        self.file = self.dir / "mark_record.jsonl"
        self.clock = clock

    # ---- writing ----

    def rows(self):
        return read_rows(self.dir)

    def verify(self):
        return verify_rows(self.rows())

    def _write(self, row):
        rows = self.rows()
        ok, bad = verify_rows(rows)
        if not ok:
            raise MarkError(f"the mark record's hash chain is broken at seq {bad}; refusing to append")
        row["seq"] = len(rows) + 1
        row["prev_hash"] = rows[-1]["hash"] if rows else "genesis"
        row["hash"] = _hash(row)
        with open(self.file, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row

    def _stamp(self, rid, what):
        _, end, _, close = parse_round(rid)
        now = self.clock.now()
        if now >= close:
            raise MarkError(f"refused: round {rid} closed at {close}; this {what} was stamped at "
                            f"{now:.3f}, after the close, so it does not count")
        return {"server_ts": round(now, 3), "clock": self.clock.mode}

    def journal(self, rid, seat, text, transport=None):
        """The seat's pre-settle journal entry for a round."""
        row = {"type": "journal", "round_id": rid, "seat": _seat(seat),
               "text": _text(text, "journal text", required=True)}
        if _transport(transport):
            row["transport"] = transport
        row.update(self._stamp(rid, "journal entry"))
        return self._write(row)

    def place(self, rid, seat, price, source, exit_line=None, mindset_note=None, note=None, ts=None, transport=None):
        """Place a new mark. Returns the receipt (the written row) — the seat
        keeps its mark_id from here; reads stay hidden until settle."""
        asset, end, _, _ = parse_round(rid)
        seat = _seat(seat)
        if source not in SOURCES:
            raise MarkError("source must be person | agent | system")
        stamp = self._stamp(rid, "mark")
        _, _, open_ts, _ = parse_round(rid)
        n = sum(1 for r in self.rows() if r.get("type") == "place"
                and r.get("round_id") == rid and r.get("seat") == seat)
        if n >= MAX_MARKS:
            raise MarkError(f"refused: a seat places at most {MAX_MARKS} marks per round — "
                            f"{seat} already has {n} in round {rid}")
        row = {"type": "place", "round_id": rid, "asset": asset, "window_end_ts": end,
               "seat": seat, "source": source, "mark_id": f"{rid}/{seat}/{n + 1}",
               "elapsed_s": round(stamp["server_ts"] - open_ts, 3),
               "price": _price(price), "ts": stamp["server_ts"] if ts is None else float(ts),
               "note": _text(note, "note"), "exit_line": _text(exit_line, "exit_line"),
               "mindset_note": _text(mindset_note, "mindset_note")}
        if _transport(transport):
            row["transport"] = transport
        row.update(stamp)
        return self._write(row)

    def move(self, mark_id, seat, price, note=None, ts=None, transport=None):
        """Move an existing mark: same mark_id, new price, its own stamps."""
        seat = _seat(seat)
        place = next((r for r in self.rows() if r.get("type") == "place" and r.get("mark_id") == mark_id), None)
        if place is None:
            raise MarkError(f"no mark {mark_id!r} to move — a move keeps an existing mark's id")
        if place["seat"] != seat:
            raise MarkError("only the seat that placed a mark can move it")
        stamp = self._stamp(place["round_id"], "move")
        spent = sum(1 for r in self.rows() if r.get("type") == "move"
                    and r.get("mark_id") == mark_id)
        if spent >= MAX_MOVES:
            raise MarkError(f"refused: a mark carries at most {MAX_MOVES} moves — "
                            f"{mark_id} has already been moved {spent} times")
        row = {"type": "move", "round_id": place["round_id"], "seat": seat, "mark_id": mark_id,
               "price": _price(price), "ts": stamp["server_ts"] if ts is None else float(ts),
               "note": _text(note, "note")}
        if _transport(transport):
            row["transport"] = transport
        row.update(stamp)
        return self._write(row)

    # ---- reading (hidden until settle; own record only) ----

    def read_own(self, seat, rid, settles):
        """A seat's own marks for a round, only once the round has a settle.
        ``settles`` maps round_id -> settle (the archive's, never the seat's)."""
        if (settles or {}).get(rid) is None:
            raise MarkHidden(f"marks for {rid} stay hidden until the round settles")
        marks, _ = assemble(self.rows())
        return [m for m in marks.values() if m["round_id"] == rid and m["seat"] == seat]

    def read_seat(self, viewer, owner, rid, settles):
        """Another seat's marks: never (own-record-only ruling)."""
        if viewer != owner:
            raise MarkHidden("no seat sees another seat's marks — the record is own-record-only")
        return self.read_own(owner, rid, settles)
