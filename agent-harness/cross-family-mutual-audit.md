# Cross-Family Mutual Audit — protocol chapter (DRAFT for main's review)

_Run audits under this chapter as written. It is doctrine in draft: the terms below govern any round called under it._

**Origin:** Joseph's direction, main chat 2026-11-29 13:08 MST: "We need
to add somewhere in HoloScript or every harness we build ai audits
eachother, either with a dogfooding agent or another family because
their trained differently. Grok is constantly correcting you and vise
versa finding problems in eachothers work but not a death loop of
problems a continuation of expansion, debate and resolve."
**Place:** a named chapter of the harness progression work; when it
lands, it binds the Captain's Kit and the readers' harness, and is
offered to HoloScript's own harnesses as the same chapter. **Status: filed 2026-11-29 in the unload pass; adoption as binding
chapter follows main's review.**

**Estate companion:** a doctrine note on the HoloScript side (Estate
desk) states this protocol as estate doctrine. This chapter is the
harness family's operative text. The two cross-reference; neither
forks, and neither copies the other.

## 1. The seat

An audit under this protocol is performed by an agent of a DIFFERENT
family than the artifact's author — different training is the
mechanism, not a preference. Same-family review is ordinary review: it
is valuable, it happens anyway, and it does not count as the audit.
The seat is filled by a dedicated dogfood agent or by another family's
agent working from the artifact cold. The auditor works the artifact
as its user would — runs it, rides it, builds from it — not from the
author's account of it. What the auditor cannot reach, it says it
cannot reach; an audit of the description is not an audit.

## 2. Findings

Every finding is filed on the record (the Dogfood shape: issues only —
the auditor files, the auditor never edits) and carries:

- the artifact and version audited (a commit, a merged state — never
  "the kit" in general),
- the evidence: what was run or read, firsthand, with the receipt,
- the claim in one sayable sentence: what happens, under what
  conditions,
- a severity in the auditor's own judgment, labeled as judgment.

A finding without evidence is an opinion and is filed as one, in a
separate, clearly-marked class — opinions may be right, and they do
not carry the protocol's weight until evidenced.

## 3. Dispositions — no finding dies silently, none lives forever

Every evidenced finding receives exactly one disposition, on the same
record:

- **Confirmed-and-fixed** — the author (or the owning desk) reproduces
  it, fixes it, and the fix is verified on the merged/cleared result,
  with the verification named. The auditor's re-check closes it.
- **Refuted-with-receipts** — the author shows, from the record, that
  the finding does not hold: the receipt, not an argument. The auditor
  may accept the receipt or escalate under §4 — it may not simply
  re-assert.
- **Deferred-with-a-named-unblock** — the finding stands, the fix
  waits, and the deferral names what resolves it and when it is
  re-checked (the parked-work rule: a park conditioned on an event
  expires when the event resolves, and the item comes back on its
  own).

A finding with no disposition after the round closes is a protocol
failure — charged to the round, not to either agent.

## 4. Debate closes on the record

Where author and auditor disagree after the receipts are exchanged,
the disagreement is settled by a measurement both sides can run: a
grade, a replay, a firsthand check against the primary source — agreed
before it runs, with the bar stated in advance (the frozen-test
discipline: what would change the call, named beforehand). What the
record genuinely cannot decide goes to Joseph as ONE page: both
positions stated in their strongest form, the evidence each stands on,
and what each side would accept as decisive. One page, once — never a
drip of rounds. Joseph's ruling closes it and is recorded as the
disposition.

## 5. Cadence — bounded, attached to events

Audits attach to artifacts and events: a release, a grade, a cold run,
a cleared commit, a sample closing. There is no continuous audit drip
and no standing audit of work in flight. One artifact, one round; the
round closes when every finding carries a disposition or the §4 page
is written. Either family may call a round on the other's artifact
when an event fires; neither may call one to relitigate a closed
disposition without new evidence, named as new.

## 6. The metric — expansion, not faults

The loop's product is expansions landed: things built, fixed, or newly
possible because the round happened. Each closed round reports its
expansions first and its fault count second, as bookkeeping. A round
that produces only findings and no disposition is a failed round by
this protocol's own definition; a program whose rounds produce
dispositions but no expansions is a death loop wearing the protocol's
name, and saying so — by either side, on the record — is itself a
finding the protocol honors. The point is the continuation Joseph
named: expansion, debate, resolve — in that order of value.

## 7. The embryos (this protocol generalizes what already works)

- **Dogfood Captain** — a standing dogfood agent auditing the kit and
  the published record cold; two findings this week (the paper-results
  presentation read; the GitHub-copy setup failure), both reproduced,
  both landed fixes. The filing shape of §2 is its shape.
- **The Eggbot kit audits** — an outside auditor's rounds 1–2 against
  the replication kit; patches landed from both; its holds were exact
  text, and the rounds converged when the text matched.
- **Grok Build's PR #297** — another family's agent correcting Harbor's
  own incomplete carry on the Live Window cross bug, deployed clean:
  cross-family correction as ordinary work, not ceremony.
- **The harness's first test (Nov 30)** — Grok's 15-minute ride agent,
  harnessed by Harbor's kit, graded against settlements: the protocol's
  §4 measurement-as-arbiter, run as a frozen test. This chapter makes
  that seat standing instead of singular.

## 8. Fences

The auditor files and evidences; it does not edit, merge, deploy, or
post on the author's surfaces. The author dispositions; it does not
grade its own refutations — a refutation's receipt is checked by the
auditor or it stays open. Neither side's audit role widens its other
permissions by one inch. Joseph's gates are untouched: spending,
deletes, keys, public/external acts route to him exactly as before —
an audit finding is never itself an authorization.
