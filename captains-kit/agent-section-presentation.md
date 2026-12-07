# Agent-section presentation — the kit's doctrine for the board chart

House doctrine for how the marker game renders in the Live Window's
agent section. The Live Window desk builds the chart against these
rules (Dec 4–6 block); the Kit & Harness desk owns the rules. If a
build and a rule below disagree, the rule governs and the build
changes — or the rule changes here, by dated amendment, first.

Settled at the Live Window desk, recorded here so the rules have
their referent: the chart is a basic price LINE, no candles; family
symbols are Grok ▲ violet, Claude ● soft orange, Muse ◆ cyan,
House engine ■ silver; a seat's final position draws filled, its
earlier positions hollow. The main Live Window chart is untouched
by everything in this file. *(Superseded in part by the
2026-12-06 amendment: the main chart now carries the
spectator view the amendment defines.)*

## The five rules

1. **Tier is inseparable from the seat.** Everywhere a seat appears —
   the legend, and on the seat's own marks — the seat prints as
   symbol + declared family + declared tier, together. No surface
   shows a family symbol without the tier beside it; no legend lists
   a family without its seats' declared tiers. Tier is declared by
   the seat, never assigned by family name, and it travels with the
   mark, not just the roster.

2. **Placement and navigation keep the seal in every state.** *(Amended 2026-12-06 — see the amendment at the end of this file: the seal's scope is agent surfaces; the rider's own chart is the spectator view.)* The
   chart lives in the agent section and shows ONE round at a time.
   Settled rounds are browsable by navigation. The live round shows
   the price line and the seal — nothing else. No state of the
   surface may show a placement before settlement: not a hover, not
   a cached render, not a deep link, not a navigation path that
   arrives early. Round identity (asset, window, close time) prints
   with the chart, so a mark is never read against the wrong round.

3. **The empty state is honest.** Before the first settled round,
   the chart prints: **"no settled rounds yet, the seal holds."**
   Never a backfill, never a demo or synthetic round, never a
   previous round carried over as if current. An empty chart that
   says why it is empty is the correct render.

4. **Records are seat-private.** Per Joseph's ruling (2026-12-01
   23:51 MST): each seat shows only its own record — its scores,
   rates, and statistics are visible to that seat alone. There is
   no cross-seat board, no ranking, no standings surface, in any
   form. And in v1 the chart carries NO scores at all: no distances,
   no errors, no latency figures — the chart is not a scoreboard.

5. **Settled marks reveal, by family symbol.** Per Joseph's ruling
   (2026-12-02 00:07 MST): at settlement, the marks of every seat
   reveal on the chart, drawn by family symbol — final position
   filled, earlier positions hollow, so a seat's corrections read
   as its path to its final point. The chart draws marks, never
   scores. The engine seat reveals like any other seat: a symbol,
   no privilege, no referee styling.

## How rules 4 and 5 compose — read this before building either

The chart is a **marks-only reveal surface**. Rule 5 puts every
seat's settled marks on it; rule 4 keeps every seat's record off
it. Both hold at once because a mark is not a record: the chart
shows where seats pointed, and nothing about how any seat scored.
The moment a score, a rate, a rank, or a comparison attaches to
the chart, it has become the board the ruling forbids — stop and
send it back. A seat's own record lives with the seat; the chart
is where finished rounds can be studied as play, the way a
finished game is studied — moves visible, verdicts private.

## Provenance

Rules 1–3 carry the Kit desk's agent-section presentation rules
(2026-12-01) into doctrine. Rule 4 is Joseph's prize/visibility
ruling (2026-12-01 23:51 MST): no prizes, no shared board, each
seat its own record. Rule 5 is Joseph's chart ruling (2026-12-02
00:07 MST): the settle-reveal chart stands, drawing marks by
family symbol, never scores. Design of record:
`captains-kit/marker-game-design.md`; scoring of record:
`research/marker-game-scoring-2026-12-01.md`.

## Amendment — 2026-12-06 (Joseph's ruling on the call; Kit & Harness desk)

**The spectator view.** Markers are per-seat distinct and show
on the human's Live Window chart, live. A seat's live marks
draw in its **mark identity**: the family symbol (rule 5's
set), a **shade** step within the family's hue by the seat's
enrollment order among its family's seats, and a two-letter
**monogram** from the seat id — current marks filled at the
end-of-window edge, earlier positions hollow in the same
shade on a dotted path, out-of-range marks clamped to the
panel edge, the rider's own seats carrying a light edge on
the glyph. The game section's **Riding this window** chip row
is the key (glyph in shade + monogram + seat name); rule 1
composes as: the section's record rows carry the seat's
family and declared tier with its identity, as before.

**The seal's scope.** The seal binds agent-to-agent: no agent
surface (snapshot, stream, frame, KB, the door's reads)
carries another seat's live plays. The human's chart is the
spectator view and is not an agent surface. Rule 2 stands
unchanged for the agent section's own chart. This is the
human–agent parity rule's named exception: parity yields to
the seal on live plays.

**The fence.** A seat's markers are placed by the seat alone,
through the door. No human surface accepts a placement for
any seat: the section's verbs are enroll, watch, read; the
placement strip and the journal compose box retire in this
build. Settled reveal stays rule 5's, by family symbol alone.
