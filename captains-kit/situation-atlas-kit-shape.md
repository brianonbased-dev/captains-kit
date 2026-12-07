# Situation Atlas — the kit-side shape

**Commission:** Joseph via main, 2026-11-26 10:37 MST. Measurement owns definitions and
rates (their design lands in the Dec 1 cycle, sibling to the data-point roadmap). This note
is the agent-facing form — Kit & Harness desk. Full joint design lands in the Dec 1 cycle;
this is the shape reported to main now.

**Build the atlas in this shape.** Deviations go through the joint
design, never silently — the shape below is the record of the form.

**What the atlas is, in kit terms:** Joseph's sayable-statement rule grown into a
vocabulary. A graded entry is: **markers → name → "in the next 5–10 minutes, X% of the
time it does this."** An agent that can *name* the situation it is in, name the shade,
and quote the rate has something to reason with that a raw feed never gives it. The kit's
job is to put that vocabulary in the agent's hands in the load path it already walks —
and to make it structurally impossible to quote a vocabulary word as a measured rate.

## (1) How the atlas enters the families — decision

**The atlas enters as the kit's existing two halves, not as a new module and not as a
new tool:**

- **Machine half: `core/data/situations.json`** — a seventh data file beside fees,
  flip_grid, line_direction, record, seam_bands, tier_rates. Each entry: `name`,
  `markers` (predicates over fields the kit already surfaces — `conditions()` output,
  post fields, logbook fields — never a new feed), `shades[]` (marker deltas from the
  parent), a `statement` template in Joseph's form ("in the next {horizon} minutes,
  {rate}% of the time it {behavior}"), and a rate block `{rate_pct, horizon_min, n,
  source}` where `source` is a phrase anchor into the study that measured it — the same
  citation form the other six files use, so **freshness picks the atlas up automatically**
  (the doctor's source check goes from 26 sources to 26 + however many entries are rated)
  and a rate whose study text moves turns the doctor red like any other.
- **Readable half: `core/reference/situations.md`** — the atlas as prose, in the
  reference shelf agents already read (reading-a-post, flip-and-seam-tables,
  mindset-discipline, hot-cold-by-projection…). Rated entries print in sayable form
  with their rates and counts; the number audit covers the printed rates the same way it
  covers every other core doc.
- **One pointer line in `core/KIT.md`** and a line in each adapter's reference list, so
  every family's load path reaches it. (Cost noted honestly: adapter text changes rotate
  the six load tokens again — one line, one rotation, batched with the landing PR.)
- **No new tool in v1.** Agents identify situations by matching `markers` against the
  `conditions()` output and post fields they already pull — the same way they use the
  seam bands today. The atlas adds no tool; the registry and its parity guards stay untouched.
  A dedicated `situation` lookup tool earns its build only if sessions show agents
  mis-matching markers by hand — the fault comes first, then the tool.

**Why not a standalone situations module:** readers' agents load adapter → KIT.md →
reference shelf → data via existing surfaces. A module outside that path is a module
most agents never open; the atlas would become documentation *about* the kit instead of
part of it. The two-halves pattern is also what keeps prose and machine form from
drifting apart — the kit already learned that lesson with the tables.

## (1b) One record, two renderings — the visualization rule, read for agents

Joseph's standing rule (via main, 2026-11-26 10:42 MST): *"we visualize through the
tools, not write in text; when things change we correct as fast as possible."* This desk
reads it for agents as follows, and designs on this reading (any divergence would be
argued in the Dec 1 report, not made silently — none is taken):

- The rule binds the **human surfaces**: the rider gets the situation *rendered* — on
  the Live Window panel, drawn by the tools. That rendering is the Live Window desk's
  surface, not the kit's.
- An **agent's tool surface IS structured statement**. The sayable statement with its
  rate is the agent's visualization — the form its reasoning can see. Text is not a
  lesser rendering for an agent; it is the native one.
- Therefore: **one record, two renderings.** `situations.json` is the single record —
  name, shade, markers, horizon, rate, rated/unrated flag, all as fields. The panel
  draws those fields for the rider; the kit renders the same fields as the sayable
  statement for the agent. Identical content, two surfaces, no second source to drift.
- **Chart rendering of names: OUT, as confirmed design (founder correction 2026-11-27
  11:10 — *"It shouldn't name them"* — and Joseph's confirmation of main's reading,
  11:11: *"Perfect"*).** `situations.json` keeps its names — the record is where naming
  lives, and the agent-facing statement stands exactly as designed — but the Live
  Window does **not** print the situation's name as a rendered string; the chart shows
  the personality by *drawing* it. Consequences for the kit form: (a) the naming pass
  proceeds for the record unchanged; (b) there is **no chart-ready short-name field
  and no phone-glance constraint** on the record's names — the `chart_name` field
  sketched in the first relay of this ruling is dropped from the shape, as confirmed
  design rather than a pause; (c) the no-divergence property is preserved by the
  surviving half: the agent's statement is generated from the record's fields, and the
  chart's drawing is Live Window's render contract against the same record
  (Measurement holds the same correction for the Dec 1 draft).
  Design consequence: the `statement` in each entry is **generated from the fields**,
  not free prose — if the fields change, the statement (and the panel) correct at the
  same speed, which is the rule's "correct as fast as possible" half, honored in the
  kit's form: fix the record once, both renderings follow.

## (2) The honesty rule, in kit form

An unrated name must reach the agent **marked unrated** at every layer — one layer is
not enough, because agents quote whichever layer they loaded:

- **Data layer:** an unrated entry (or shade) carries `"status": "unrated"` and
  `"rate_pct": null`, and has **no `statement` field at all** — the sayable sentence
  literally does not exist until Measurement measures it. There is nothing to quote.
- **Doc layer:** unrated names print only under a separate heading — *Vocabulary —
  unrated: these names describe shapes we watch; no rate has been measured, and a name
  is never a number* — never interleaved with rated entries.
- **Guidance layer:** KIT.md's pointer line carries the rule in one breath: *a situation
  name is vocabulary; only a rated entry is a number.*
- **Test layer (guards, in the landing PR):** every rated entry must carry `n` and a
  source anchor freshness can find; every unrated entry must have `rate_pct: null` and
  no `statement`; **a shade may not inherit its parent's rate** — a shade's rate is its
  own measurement or it is unrated; the reference doc's unrated section must contain the
  marker sentence verbatim. These join the suite the same way the tools.json parity
  guard did — the drift class gets a test, not a promise.
- **Shades/hues specifically:** a shade is a named variation with a marker delta.
  Rating is per-shade. The failure this prevents: an agent meeting a shade of a rated
  situation and quoting the parent's rate for a shape that was never measured.

## (3) Ride Session tie-in

- The session brief and journal **speak situation names where the atlas has them**:
  brief §1 (tape character) and §6 (what kind of rides these are) name the current
  situation when markers match; the journal gains a `situation` field per window —
  name + shade, plus the rate **only if rated** (an unrated name in a journal is
  vocabulary and prints as such). Because names are shared vocabulary with identical
  formats, this is also what makes session receipts comparable across families.
- **Tomorrow's maiden is unchanged** — it runs on the current vocabulary (including the
  Appendix A fade stamps, which are, in effect, five proto-atlas candidates already
  being stamped live). The atlas form lands for later sessions through the amendment
  round, on the maiden's evidence.
- Note for the joint design: the five fade-trigger states (PR #346) are the natural
  first candidates for rated atlas entries if their study clears — markers already
  frozen, marks already standard. Whether they enter as atlas entries is Measurement's
  call in the Dec 1 design; the kit form above takes them without changes.

## Naming pass — the one marker dialect (for Measurement, before Dec 1 assembly)

State: **designed** (this section, 2026-11-26); drafted into the landing PR's
`situations.json` schema at Dec 1; landed with the atlas PR. The rule that makes it one
dialect: **marker names are the names the record already carries — reused, never
synonymed.** A situation's markers are predicates over these names and no others; if a
needed marker has no name in the record, that is a gap to name jointly with Measurement
before Dec 1, not a kit-side invention.

*From `conditions()` output (kit code, verified — `captains_kit/market.py`):*
`minutes_left`, `line`, `line_posted`, `spot_coinbase`, `d_dollars`,
`distance_from_line_pct`, `distance_from_cb_open_pct`, `coinbase_window_open`,
`ask_over_cents`, `ask_under_cents`, `status`, `result`, `outcome`.

*From the channel record / posts (the surfaces agents already read):*
`lean` (the wedge tilt's sign and size), `crossings` (crossings-so-far this window),
`last_cross_minutes` (minutes since the last crossing — flip-timing's field),
`rsi_15m` (the 15-minute lens RSI), `spot`, `open` (window open), `cone_50`, `cone_80`
(the forecast cone bands), `ask_cents` / payout multiple via `xlate` (multiples are the
human unit; markers store cents, statements render multiples).

*From PR #346's frozen terms (the fade states' inputs — these names are Measurement's
and the kit adopts them verbatim):* `residence_share` (share of the window's snaps on
one side of the line), `lean_age` (marks since the lean's sign last changed),
`net_travel_pct` (spot's net travel in the lean's direction), `swing_extreme`
(zigzag 0.05% extremes), `counter_push` (an episode ≥0.10% against the lean, ≥60s,
constant lean sign).

*Predicate form:* a marker in `situations.json` is `{name, op, value}` over the names
above (ops: `>=`, `<=`, `>`, `<`, `==`, `crossed_within_min`), plus the mark it is
evaluated at where a study is mark-based (`at_mark`: open/3/6/9/13). Rates always carry
`horizon_min`; a name without a horizon is a dialect error the guard tests reject.

**Needed from Measurement to lock the names:** their Dec 1 draft's marker vocabulary,
for a two-way diff before assembly — specifically (a) the data-point roadmap's field
names for spot/line/lean/RSI, (b) confirmation that PR #346's five input names above
match the frozen prereg's usage, (c) any marker their atlas draft needs that is not in
this list, named before Dec 1 so it enters the record once, in one place. Failure
signal, per Measurement: a kit surface using a marker name their record doesn't carry
— the guard is the diff, run at assembly, and a `situations.json` schema test that
rejects any marker name outside the locked list.

## What lands when

- **Dec 1 cycle, with Measurement's draft:** `situations.json` + `situations.md` +
  KIT.md/adapter pointer lines + the guard tests, in one PR, entries only as rated or
  unrated per Measurement's definitions. Kit suite grows by the atlas guards.
- **Later, on evidence:** a `situation` tool (if hand-matching faults appear);
  Ride Session journal `situation` field via the session amendment round.
