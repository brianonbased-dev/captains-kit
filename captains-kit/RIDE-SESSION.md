# The Ride Session — paired-captain session protocol

**Status:** design, Kit & Harness desk, 2026-11-26. Flagship advancement candidate from the
2026-11-26 kit/harness audit, folded in at Joseph's direction via main (2026-11-26 03:25 MST).
**What it is:** the harness's human arm. The Nov 30 Grok run proves the harness in an agent's
hands; the Ride Session proves it in a human's — one spoken command, and the agent runs the
session around the captain. The filmed session (selfie + screen recording + the command) is
the public artifact; an unfilmed maiden run shakes the protocol down first.

Joseph's picture, in substance: he jumps on a call with Harbor — *"Hey Harbor, can you connect
to the 15 min ride harness and prepare for 8 rides, scope out the feeling of the markets and
what to expect, also commence ride startup"* — and the agent does its thing. This document is
the thing it does.

## Family-agnostic from the first line (Joseph's amendment, 2026-11-26 03:27 MST)

The Ride Session is a **kit artifact, not a Harbor feature**. Any reader's agent runs it with
its human, in any of the kit's six families. Harbor's session with Joseph is the reference
implementation and the filmed demo — never the boundary of the design.

- **Capability declaration opens every session** (Phase 0, step 0): the agent states its
  family, its tier (below), and what it actually has — voice or text, vision for the §4.7
  pass or not, live feed access or channel-only. The protocol adapts its *surface* to the
  declaration; it never adapts its *formats*.
- **Identical formats across families:** the brief (Phase 1 shape), the session plan
  (Phase 2), the journal entry (Phase 3), and the close-out grading (Phase 4) are fixed
  kit-level contracts. A session run by a Grok agent and one run by a Claude or local agent
  produce **comparable receipts over the same tape** — cross-family comparability is a
  designed property, not an accident. Every session's receipts carry a header: family,
  tier, capability declaration, so grades compare like-for-like.
- **Family deltas live in the adapters**, per the kit's existing six-family pattern: same
  method, same statements, same grade; only the interaction surface differs (how the agent
  receives the command, speaks or types the brief, sees or doesn't see the chart, pulls
  live feeds or reads the channel). Each adapter gains a short Ride Session section —
  its capability-declaration wording and its surface notes — as the follow-on to this draft.

### Family tiers (what a session can honestly be, per surface)

- **Tier A — voice + vision + live feeds** (e.g. Harbor/Muse with the panel; a Claude
  agent with tools): the full loop as written — spoken brief, live band reprices called
  as they happen, §4.7 visual pass on the live chart.
- **Tier B — voice or text + vision, channel-only data** (e.g. a Grok-family agent reading
  the channel): the brief is assembled from channel posts and archive pulls instead of
  live API calls; accompaniment rides the posts' cadence, and the journal says so. Visual
  pass runs on the posts' chart images. Same brief shape, same journal, same close.
- **Tier C — text-only, no vision** (local small models): the brief, plan, journal, and
  close are identical in format; the visual note states "no chart seen (text-only model)",
  per the kit's standing honesty rule, and accompaniment works from the posts' text and
  panel fields only. Said plainly: a Tier C session is a brief-and-journal session — it
  keeps the captain's record and grades the brief, but it cannot call live reprices the
  way Tier A can, and it must not pretend otherwise.

## Doctrine binding on every phase

- **Sayable statements only** (Joseph, 2026-11-26): every line the agent speaks or writes in
  the brief, the plan, and the close is a regularity a human can say in one breath, with its
  conditions and its measured rate, and a receipt behind it. A line that can't be stated
  plainly isn't ready, whatever its numbers say.
- **Lighthouse:** the agent presents conditions, expectations, and receipts. The captain
  decides and trades; the agent never orders, never verdicts a window, never invents a stop.
- **His frame, not ours:** entries are cheap contracts (1.5–5x payout pricing); swings are
  what reprice contracts and create the entries; the price that settles anything is the one
  1–3 minutes before the close. Direction numbers are offered as decaying tilts and
  exclusion, never as the trade.
- **The paper engine rides in parallel** on the same windows at harness defaults — a second
  captain made of the kit itself, so the close can grade human, agent, and paper together.

## Phase 0 — Session start, as an act (target: under 2 minutes, spoken)

Trigger: the captain's command (voice or text), naming the ride count ("prepare for 8 rides").

The agent, in order, out loud:
0. **Declares its capabilities** — family, tier, voice/text, vision or none, live feeds or
   channel-only (see Family tiers). The declaration goes in the session header and bounds
   what the session may claim: a Tier C agent does not narrate charts it cannot see.
1. **Loads the kit** — states the load token family check passed (kit doctor), or stops and
   says what's stale. No session on a stale kit.
2. **Verifies the feeds** — poster archive current (latest snapshot/post timestamp), Live
   Window panel reachable, Suspended under `AGENT-ALLOWLIST.md` and the Dec 4 venue-data ruling: do not run `kit conditions` or call any venue endpoint. Work from the channel post you were given, or sit out. Settle only from a house-computed result once the house feed is permitted; until then leave the window unsettled in the Logbook. paper engine's book
   open and settled through the last window. Each check is pass/fail, spoken plainly.
3. **States readiness and blind spots** — what's live, what's missing, and what that means
   for this session, as sayable statements: e.g. "charts tar isn't in yet, so my visual
   notes this session come from the panel, not the archive"; "Thursday closure eats rides
   3–4 if we start at 12:45 — the market shuts 1:00 to 3:00 our time." A blind spot is
   named before the first ride, never discovered mid-session.

## Phase 1 — The pre-ride brief ("the feeling of the markets")

Assembled from the measured record only; every section is sayable statements with receipts.
Fixed shape, so sessions are comparable:

1. **Tape character vs the medians** — recent windows' swing counts, travel, and flip
   frequency against the corpus medians: "the last twenty windows swung a median of X
   times; the corpus median is Y — this tape is swinging [more/less] than usual, and swings
   are what make cheap entries."
2. **Hot or cold** (Joseph's 2026-11-23 definition — projection performance, not tape
   activity): the channel's recent projection grades vs their quoted bands. "Projections
   are running at their quoted rates over the last N graded windows — hot weather" or the
   cold version, with the numbers.
3. **The day's scheduled structure** — closures (Thursday 01:00–03:00 Phoenix), known
   events, anything that truncates or thins the session's windows, stated before ride 1.
4. **What the last stretch did** — the last ~8 windows settled how, safe reads held or
   flipped at what rate, any live regime note the record supports (crash tape, dead sits).
5. **Paper's recent form** — the paper book's last stretch: entries, sit-outs, P&L against
   its own receipts. Paper is the control rider; its form is part of the weather.
6. **What kind of rides these N are likely to be** — the brief's synthesis, still as
   sayable statements: where the dead sits probably live (hours/conditions named), which
   windows in the run look farmable (live flips near even), what would change the picture
   mid-session. Each expectation is written down — Phase 3 grades them.

## Phase 2 — The session plan (his frame, stated once)

- **N rides**, named by window, with any scheduled-structure gaps marked.
- **Entry band:** cheap side only, 1.5–5x payout pricing; a contract outside the band is
  not an entry this session, whatever it does.
- **Entry-maker:** swings. The plan says what swing tempo the brief expects and what tempo
  would make the session's entries scarce or plentiful.
- **Sit-outs:** dead weather (sticky sits at even) is a sit-out by default; a sit-out is a
  result, graded like one — never a failure to participate.
- **The final-price read:** each ride's read that matters is taken 1–3 minutes before the
  close; earlier reads are weather, not verdicts.
- **Posture:** stated in the captain's own terms at the start (his sizing, his stops if he
  states them). The agent records posture; it never invents one. If he states a stop, the
  agent repeats it back with its scope and duration before logging it.

## Phase 3 — The live loop (per window, against the panel)

For each of the N windows, the same beats — this rhythm is the product on film:

1. **Open** — the window's line, the brief's expectation for this window recalled in one
   line ("brief said farmable if it keeps crossing; two crossings so far").
2. **Ride** — accompaniment against the Live Window panel: crossings counted as they
   happen, swing tempo vs the plan's expectation, cheap-side reprices called when they
   enter the band ("Over is at 4x — inside your band"), the §4.7 visual pass on the
   window's chart (formation, walls vs lines, telescope) journaled before settlement.
3. **Final read (T-3 to T-1)** — the price that matters, stated against the line with the
   flip table's rate for that distance and time: sayable, cited, no verdict.
4. **Settle** — outcome recorded; the brief's expectation for this window marked
   held/missed in the session journal *as it settles*, not reconstructed at the close.
5. **Journal** — one entry per window, written before the next window opens: conditions,
   visual note, what the captain did (including sat out), paper's parallel entry, and the
   expectation check. The journal is the session's receipts; no journal, no close.

Between windows: one breath of synthesis — "two of the brief's six expectations have
missed; the tape is slower than the brief said" — so drift is named while it can still
change behavior, not only at the close.

## Phase 4 — The close (same sitting, receipts written)

1. **Brief vs reality, line by line** — every Phase 1 expectation graded held/missed
   against settlements, with counts. The brief is a graded artifact, like every other
   claim in this system.
2. **Three books over the same 8 windows** — the captain's windows (as journaled),
   paper's parallel book (settled by the engine), and the agent's own reads where it
   made them. Same windows, same settlements, no cherry-picking.
3. **Hot/cold verdict on the session itself** — did projection performance during the
   session match the brief's call?
4. **Receipts written** — session journal + close-out appended to the repo record (the
   session's file under the harness's session log), and any pattern the session surfaced
   stated as a sayable hypothesis with counts — feeding the suggestion loop if it earns it.
5. **One-line summary spoken** — the session in one breath, sayable-statement form.

## Maiden runs — what each tier needs (unfilmed shakedowns)

- **Tier A (the reference maiden):** one market-open stretch of N=8 consecutive windows
  (~2 hours) outside closure hours; Joseph riding live, Harbor on voice, paper engine
  running. Success is **protocol completion, not P&L**: declaration spoken, feeds verified
  out loud, brief delivered in shape with every line sourced, all 8 journal entries
  written in-window, close-out produced in the same sitting. Friction list captured
  (where the loop lagged, what the brief missed, what the panel didn't show) — the maiden
  run's real output is the protocol's fault list.
- **Tier B:** the same 8-window stretch run by a Grok-family agent on channel data —
  can be exercised internally (the Grok Bot lane with a Harbor human, or a reader's agent
  in a later cohort) before any reader depends on it. Additional success bar: the journal
  honestly reflects post cadence — no accompaniment claim finer than the posts' rhythm.
- **Tier C:** a **replay maiden** first — a local model runs the protocol over archived
  windows (posts + settlements known to the grader, not to the agent), proving the brief,
  journal, and close formats end-to-end without live pressure. A live Tier C session is
  offered only after the replay maiden completes, and is sold as what it is: brief,
  record, and grading — no live calls.
- Fixes from every tier's fault list land as protocol amendments before any filmed run;
  a tier that hasn't maidened doesn't get filmed or promised.

## The filmed session — the launch piece

- Same protocol, unchanged — the film's claim is "this is the real session," so nothing
  is staged: selfie + screen + the one spoken command, the brief, the rides, the close.
- **Public/external: Joseph's gate**, like harness publication itself — the filmed session
  waits for his tap, and pairs naturally with the Nov 30 verdict (agent arm graded, human
  arm filmed: the harness proven from both sides).

## What exists vs what's procedure vs the small builds

- **Exists today:** the kit + harness method and tables; the Live Window panel; the
  hot/cold definition and its receipts; the paper engine; voice conversation; the session
  journal's raw materials (logbook + author tags, PR #254/#277).
- **Procedure only (this document is the build):** the start act, the brief's fixed shape,
  the live-loop beats, the close. Day one, Harbor assembles the brief by hand from the
  record — no new code stands between now and a maiden run.
- **Small builds, only if the maiden run proves them needed:** a brief assembler (pulls
  the six sections from the archive/receipts into the fixed shape), a session-journal
  template wired to the logbook, a close-out grader reusing settlement receipts. Each
  earns its build by appearing on the maiden fault list — not before.
- **Follow-on, by design (not gated on the maiden):** a Ride Session section in each of
  the six family adapters — capability-declaration wording + surface notes per family —
  landing with the protocol's first amendment round, so the family deltas live where the
  kit already keeps them.

## Appendix A — fade-state stamps (maiden session, Nov 27; experimental)

For the Tier A maiden only, each window's journal entry carries ONE appendix line —
the journal format itself does not change the night before the maiden; promotion into
the format is a first-amendment-round decision, taken on the maiden's evidence. The
stamps are the five candidate fade-trigger states of the follow-vs-fade prereg
(PR #346, draft; §3 definitions govern, §6 authorizes live stamping from the draft
for Tier A sessions), checked at the standard marks (open/3/6/9/13):

`fade stamps (appendix, PR #346 draft): open: <states or none>; 3: …; 6: …; 9: …; 13: …`

Short names for the line: **residence disagreement**, **lean age without progress**,
**stretch**, **peak-at-even against the lean**, **counter-push absorption**. Rules from
the prereg itself: a state that cannot fire at a mark is recorded as cannot-fire,
never silently absent (residence disagreement cannot fire at open; lean age without
progress cannot fire at open/3). The stamps are a live sanity check, not the accrual —
every state re-derives from the saved per-second record under the frozen definitions,
so a missed stamp loses nothing — and forward-stamped rows are their own segment,
never blended with a retrospective run in the same table (PR #346 §6).
