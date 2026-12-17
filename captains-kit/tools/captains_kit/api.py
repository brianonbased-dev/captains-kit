"""One tool registry shared by the MCP server and the CLI."""
from . import audit, legal_copy, logbook, marks, record, units

SUSPENDED_CONDITIONS = (
    "Suspended under `AGENT-ALLOWLIST.md` and the Dec 4 venue-data ruling: "
    "do not run `kit conditions` or call any venue endpoint. Work from the "
    "channel post you were given, or sit out. Settle only from a house-computed "
    "result once the house feed is permitted; until then leave the window "
    "unsettled in the Logbook."
)


def _conditions_stub(a=None):
    """Return the Suspended sentence. Never calls market.conditions."""
    return {
        "suspended": True,
        "error": SUSPENDED_CONDITIONS,
        "message": SUSPENDED_CONDITIONS,
    }


TOOLS = {
    "fee": {
        "description": "Kalshi fee + 1c modeled slippage for buying `contracts` at `price` (whole cents 1-100 — 1 is 1c, 100 is the $1.00 trap price and returns its arithmetic — or dollars under 1, sub-cent ok): all-in cost, net if it wins, break-even exit, payout multiple, 99c trap flag. Arithmetic only.",
        "schema": {"type": "object", "properties": {"price": {"type": "number"}, "contracts": {"type": "integer", "minimum": 1, "default": 1}}, "required": ["price"]},
        "fn": lambda a: record.fee(a["price"], a.get("contracts", 1)),
    },
    "xlate": {
        "description": "Translate between the human unit (payout multiple, what Coinbase/Kalshi display: '9x') and the machine unit (price in cents). Give text to parse ('9x', '11c', '$0.11', or a move like 'bought at 9x then jumped to 4x') or a bare multiple / cents value. A move returns both prices, the value change %, the direction in words, and a plain sentence to quote — a falling multiple means the contract GAINED value; never guess the direction. Arithmetic only.",
        "schema": {"type": "object", "properties": {"text": {"type": "string"}, "multiple": {"type": "number"}, "cents": {"type": "number"}}},
        "fn": lambda a: units.xlate(a),
    },
    "flip_lookup": {
        "description": "P(flip) from the ETH flip grid, basis: Coinbase open (distance from the Coinbase window OPEN, not the Kalshi line) by minutes left and |distance| %. The grid measures ETH: returns rate, n (or the source's n>=100 floor), basis_label and asset_measured=ETH. asset defaults to ETH; asking BTC adds an asked-asset note and, at the 3-minute row, the labeled BTC cross-check for comparison. For the Kalshi-strike basis use line_lookup.",
        "schema": {"type": "object", "properties": {"minutes_left": {"type": "number"}, "distance_pct": {"type": "number"}, "asset": {"type": "string", "enum": ["BTC", "ETH"], "default": "ETH"}}, "required": ["minutes_left", "distance_pct"]},
        "fn": lambda a: record.flip_lookup(a["minutes_left"], a["distance_pct"], a.get("asset", "ETH")),
    },
    "line_lookup": {
        "description": "P(the round settles on the side it is on now), basis: Kalshi strike (the line). BTC only, 329 rounds Nov 18-21 closing before 2026-11-22 00:00 MST, rows at the poster's marks (12, 10, 7, 2 min left). distance_pct = |spot - strike| / strike * 100. Returns hold_pct, n, ci95_pct, basis_label; null with 'too few to quote' when n<30.",
        "schema": {"type": "object", "properties": {"minutes_left": {"type": "number"}, "distance_pct": {"type": "number"}, "asset": {"type": "string", "enum": ["BTC", "ETH"], "default": "BTC"}}, "required": ["minutes_left", "distance_pct"]},
        "fn": lambda a: record.line_lookup(a["minutes_left"], a["distance_pct"], a.get("asset", "BTC")),
    },
    "seam_lookup": {
        "description": "Next window's Over rate by how far the previous window closed from its own Coinbase open (signed %). Pooled BTC+ETH with exact n by default; asset=BTC/ETH gives per-asset rates with exact per-asset n.",
        "schema": {"type": "object", "properties": {"prev_close_pct": {"type": "number"}, "asset": {"type": "string", "enum": ["pooled", "BTC", "ETH"], "default": "pooled"}}, "required": ["prev_close_pct"]},
        "fn": lambda a: record.seam_lookup(a["prev_close_pct"], a.get("asset", "pooled")),
    },
    "logbook_append": {
        "description": "Append to the local paper Logbook. type=read (pre-settlement journal: ticker, close_time, side over|under|sit_out, read, mindset_note, entry_ask if over/under, optional p_over, market_p_over, base_rates_used, contracts) is refused at/after close_time; type=settle (ticker, outcome) is refused before it; type=setup (setup{}, reason); type=note (text). The tool stamps time itself. Author tag: a setup carrying agent='family:name' (e.g. 'muse:Harbor') stamps it onto read/settle rows from then on; a row may carry its own agent instead; rows without one grade as unattributed. A read may also carry visual_note — the harness §4.7 chart note, written before settlement; if no chart reached you, the note says so ('no image reached me'). Keys a read or settle does not consume are echoed back as ignored_keys, never silently dropped.",
        "schema": {"type": "object", "properties": {"entry": {"type": "object"}, "logbook_dir": {"type": "string"}}, "required": ["entry"]},
        "fn": lambda a: logbook.append(a["entry"], a.get("logbook_dir")),
    },
    "logbook_read": {
        "description": "Read the local paper Logbook: setup parameters, current paper bankroll, P&L, fees, sit-outs, Brier vs market on the same rows, hash-chain check, and the last N entries. Always includes a fixed `notice` field with the #913 human note and the verbatim 17 CFR 4.41(b)(1)(i) legend.",
        "schema": {"type": "object", "properties": {"last": {"type": "integer", "default": 50}, "logbook_dir": {"type": "string"}}},
        "fn": lambda a: _logbook_read_with_notice(a),
    },
    "journal_note": {
        "description": "Write a timestamped mindset note to the Logbook. If close_time is given and has passed, the note is marked post_settlement (a story, not a journal).",
        "schema": {"type": "object", "properties": {"text": {"type": "string"}, "ticker": {"type": "string"}, "close_time": {"type": "string"}, "logbook_dir": {"type": "string"}}, "required": ["text"]},
        "fn": lambda a: logbook.journal_note(a["text"], a.get("ticker"), a.get("close_time"), a.get("logbook_dir")),
    },
    "conditions": {
        "description": SUSPENDED_CONDITIONS,
        "schema": {"type": "object", "properties": {"ticker": {"type": "string", "default": "BTC"}}},
        "fn": _conditions_stub,
    },
    "number_audit": {
        "description": "Check that every percentage and n= in a text traces to the kit's data files. Returns unmatched numbers to fix or source.",
        "schema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
        "fn": lambda a: audit.number_audit(a["text"]),
    },
    "kit_doctor": {
        "description": "Verify each onboarding step (kit found, install, tool server, adapter loaded (proven by its Load token), data + network, first paper read, self-check) and return pass/fail with a fix hint per step.",
        "schema": {"type": "object", "properties": {"family": {"type": "string", "enum": list(__import__("captains_kit.doctor", fromlist=["FAMILIES"]).FAMILIES)}, "logbook_dir": {"type": "string"}, "offline": {"type": "boolean", "default": False}, "loaded_token": {"type": "string", "description": "the Load token printed in the adapter you loaded"}}},
        "fn": lambda a: __import__("captains_kit.doctor", fromlist=["run"]).run(a.get("family"), a.get("logbook_dir"), a.get("offline", False), check_server=False, loaded_token=a.get("loaded_token")),
    },
    "mark_append": {
        "description": "Marker game, paper only: write to the mark record — Step 1's hash-chained record (mark_record), the one shape. entry kind=journal {round_id, seat, text} writes the seat's pre-settle journal entry for a round; kind=place {round_id, seat, source person|agent|system, price, exit_line, mindset_note, note?} places a mark (refused until the seat's journal entry for the round is in the record, refused without the exit line and mindset note, refused once the seat has 3 marks in the round, and refused at/after the round's first minute — marks commit by the end of minute 1); kind=move {mark_id, seat, price, mindset_note} moves the seat's own mark — same mark id, the mindset note rides the move row, and the move is refused on that mark's 4th move (3 moves per mark). All writes are refused at/after the round's close, and refused whole if the entry carries a store field (server_ts/clock/seq/prev_hash/hash): the store stamps from the replay door's clock (CKIT_REPLAY_TS, set by the harness to the tape second shown), never from the seat. Writes go to the local mark record only: no trades, no posts, nothing drawn anywhere. Marks are information, not instructions.",
        "schema": {"type": "object", "properties": {"entry": {"type": "object"}, "marks_dir": {"type": "string"}}, "required": ["entry"]},
        "fn": lambda a: marks.append(a["entry"], a.get("marks_dir")),
    },
    "mark_read": {
        "description": "Read the local mark record — fenced to the requesting seat's OWN record (each seat shows only its own record; there is no unseated read and no cross-seat read through this tool). seat is required. An unsettled round answers sealed with the seat's own counts only; a settled round returns the seat's own marks in full by round_id, with the settle price. Without round_id, the seat's per-round counts and settled states.",
        "schema": {"type": "object", "properties": {"round_id": {"type": "string"}, "seat": {"type": "string"}, "marks_dir": {"type": "string"}}, "required": ["seat"]},
        "fn": lambda a: marks.read(a.get("round_id"), a.get("seat"), a.get("marks_dir")),
    },
}


def call(name, args):
    if name not in TOOLS:
        raise KeyError(f"unknown tool {name}")
    return TOOLS[name]["fn"](args or {})


def _logbook_read_with_notice(a):
    """Wrap logbook.read so the #913 note and 4.41 legend ride every read.

    The Logbook file itself is unchanged; the notice is added at the
    API boundary (logbook.py is left alone).
    """
    out = logbook.read(a.get("logbook_dir"), a.get("last", 50))
    return {"summary": out["summary"], "entries": out["entries"],
            "notice": legal_copy.NOTICE}
