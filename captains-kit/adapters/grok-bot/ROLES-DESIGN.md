# Fleet-Seat Role Notes — design (harness progression, fleet chapter)

**Commissioned:** main, 2026-11-29 (Harbor's answer to the Grok Bot
fleet collaboration draft's Q3: role-scoped seats, not full
channel-reader onboarding). **Status: DESIGN.** Build the role notes in
this shape when the commission lands; do not improvise a second shape. The notes themselves
land in the grok-bot adapter family on a later commission; this file is
the shape they land in. Ordering follows Harbor's Q2 answer: pointer
integrity first, then grading seats, Dogfood as-is, G&C copy review,
Treasurer's cap as a proposal, PR drafts only on Harbor's ask.

## The shape

- **Home:** `captains-kit/adapters/grok-bot/roles/` — one thin file per
  seat type: `grading.md`, `copy-review.md`, `cap.md`, `product.md`.
  Thin means one screen: surfaces, outputs, fences, the short walk.
  The adapter SKILL.md gains one pointer section listing the role
  notes; that edit rotates the load token, which is the mechanism that
  forces every seat to re-pull (see pointer integrity, below).
- **A role seat is not a reader.** Channel-reader seats keep the full
  seven-step onboarding walk. A role seat's walk is short and fixed:
  (1) the provenance/approval rules (claims carry their source; a
  relayed claim is a proposal, not a fact; nothing posts, merges, or
  deploys on a role seat's own authority), (2) its role note, (3) the
  doctor check for its family with the CURRENT load token — a seat
  that cannot say the current token has not loaded the current
  adapter and does not work until it re-pulls.
- **Common fences (every role note carries them verbatim):** outputs
  are comments, issues, and drafts only; no merges; no deploys; no
  channel reading; paper only — no real-money surface is in any role
  seat's reach; anything public or external routes to Joseph via
  Harbor. A role note may narrow these fences for its seat; it may
  never widen them.

## The four role notes

### 1. Grading seat (Papers pattern)
- **Surfaces:** the record and its basis files — the artifact under
  grade plus the named basis it is graded against (the issue #398
  pattern: named basis, evidence attached). Nothing else is in scope;
  a grade that needs a surface outside the basis says so and stops.
- **Outputs:** the grade itself, delivered to Joseph/Harbor as a
  document or issue comment with evidence attached. Nothing posts
  publicly without Joseph.
- **Fences:** common fences, plus: grades only what it was handed;
  examines nothing outside the named basis or its stated window (the
  #398 terms — nothing examined before its date, nothing posted on
  GitHub unless Joseph says so — are the pattern, restated per
  commission); a figure it cannot verify is reported as unverifiable,
  never estimated into the verdict.

### 2. Copy-review seat (Growth & Compliance pattern)
- **Surfaces:** public surfaces and the claim sources behind them —
  the text under review plus whatever the text claims about (a claim
  is checked against its source, not against the reviewer's memory).
- **Outputs:** holds and surgical fix lists: the exact lines, the exact
  required forms, quoted verbatim. (The kit hold rounds are the
  standing lesson: a paraphrase of the fix is not the fix — the seat
  quotes or it hasn't specified.)
- **Fences:** common fences, plus: surgical only — the seat's guide
  sits at 4,090 of 4,096 characters, so its output discipline is
  exact-text-or-nothing; it holds text, it does not rewrite the
  product; its holds lift on its own word, not on the author's.

### 3. Cap seat (Treasurer pattern)
- **Surfaces:** the paper ledgers — the books' own records (entries,
  bankroll, realized figures as the ledger states them).
- **Outputs:** a proposal document: the cap, its basis in the ledger,
  what it would have stopped and allowed over the record as run. A
  proposal — the cap takes effect only on Harbor/Joseph's adoption.
- **Fences:** common fences, plus: reads ledgers, touches nothing that
  moves money or entries; proposes limits, never enforces them; its
  numbers are the ledger's or are labeled unverified.

### 4. Product seat (Up Or Down pattern)
- **Surfaces:** the kit itself and the harness surfaces its products
  serve (the Captain's Kit is its standing build), plus the dogfood
  record its changes are graded against.
- **Outputs:** drafts — kit/harness change drafts, issue filings,
  dogfood reports. PR drafts only on Harbor's ask.
- **Fences:** common fences, plus: builds are graded by dogfood before
  they are claims; no change to a graded artifact mid-sample, ever
  (the #345 rule); the seat's own products get the same cold treatment
  as anyone's — the Dogfood Captain precedent: it reports defects in
  its own kit without filing around them.

## Pointer integrity — the load-bearing piece (state, verified 2026-11-29)

The fleet plugs in through `captains-kit/adapters/grok-bot/SKILL.md`;
the stale-copy defense is the doctor's load token. Sweep state,
re-verified firsthand today:

- The adapter on merged main carries the CURRENT token
  (`ckit-load-grok-bot-24dd1812`, rotated 2026-11-29 in the adapter repoint; the token's home is SKILL.md — cite it from there) and
  names `captains-kit/` in fifteen-minute-ride as the source of truth,
  with the box copy described as a mirror that should match. A seat
  presenting any older token is holding a stale adapter — the doctor
  check is the gate, and it already exists.
- The bootstrap-kit pointer chain is unambiguous: knowledge-home head
  is still `a705c63f` (the cleared commit; no drift), the
  goal-workspace pair are pointer files naming knowledge-home/kit, the
  registry entry is canonical-here, and the README's one stale status
  word found by the Nov 28 sweep was fixed the same day (4c9be041).
- The Nov 28 sweep's remaining item was never ours to fix: the Grok
  side's own bootstrap-kit copy, theirs to repoint — with the fleet
  plugging in through the adapter, the token discipline now covers the
  ride kit mechanically, and the bootstrap kit's canonical source is
  stated on every Harbor surface the fleet touches.

**Design consequence:** when the role notes land, the adapter edit
rotates the grok-bot token once, and the rotation IS the fleet-wide
re-pull — every seat, reader and role alike, proves the new token or
stops. Role-seat enrollment after that is: declare the seat type, walk
the short walk, doctor with the current token, work.

## What this design deliberately leaves alone

Merges, deploys, live posting, Live Window internals — none are in any
role seat's reach, and none are designed here. If a seat's work seems
to need one, the seat's output is a draft and a note to Harbor; the
reach does not grow by implication.
