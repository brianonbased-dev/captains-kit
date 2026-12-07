# Harness run — the reads delivery spec (Kit & Harness desk, 2026-12-02)

Commission: Joseph, approved in main chat 2026-12-02. The stall
this spec closes, plainly: the harness run opened 2026-11-30 and
has no READS.jsonl anywhere, because no delivery surface was ever
specced — the prereg says the rig collects the reads and never
says from where. A delivery surface that isn't specced doesn't
exist. This is the spec. It changes nothing in the frozen prereg
(`research/agent-harness-grok-test-prereg-2026-11-22.md`), the
rig pins, the three bars, or the 2026-12-14 NOT GRADEABLE stop.

The starting shape is the ferry pattern the marker game settled
(round-trip spec, 2026-12-01 §6): one named surface, two
transport modes declared on the face, the same store either way.

## 1. Where the reads land

One path, in this repo:

  `agent-harness/runs/2026-11-30/READS.jsonl`

The whole run lives in that directory. At freeze time the rig
operator runs the pinned runner against the repo copy and the
`freeze-record.json` it writes lands beside the reads file in
the same directory, committed before any settlement is fetched —
the prereg's ordering, made literal. `SETTLEMENTS.jsonl` joins
them at grade time, fetched by the grading side only, after the
freeze commit. The run's remaining outputs (both ledgers, the
harness arm's mindset notes, pattern hypotheses, setup record,
and end-of-test knowledge store — the prereg's Outputs list)
travel the same road into the same directory at test end.

The grading side reads only from this path on main. A reads file
anywhere else — a box directory, a chat paste that never landed,
another branch — is not the run's reads.

## 2. The transfer step — who moves the reads, and how

The subject (Grok's 15-minute ride agent, both arms) produces
the reads in its own sandbox. Two modes move them; the lane
declares which one it is running, on issue #419, before its
first batch:

- **Lane-direct.** The lane appends its reads to the named path
  by pull request, in batches — at least daily while collecting,
  each PR titled with the running eligible-window count it
  carries (e.g. "READS batch 4 — 137 windows"). The grading side
  merges transport PRs without editing content: merging is
  transport, not authorship, and any hand-edit between the
  subject's file and the freeze would break the chain of custody
  the freeze exists to prove.
- **Ferry.** If the lane cannot push to the repo, each batch
  travels as ONE paste through the lane's session with the
  house: the lane posts the batch on issue #419 as a single
  JSONL block, with the batch's row count and its sha256 printed
  in the same comment. The rig operator (Kit & Harness desk)
  writes what it received, byte-exact, to the named path by PR,
  and verifies the landed file's hash against the lane's printed
  hash before merging. A mismatch rejects the batch whole — it
  is re-sent, never repaired by hand.

Both modes land in the same file, appended in window order.
Appends only: a delivered row is never edited or removed by
either side; a correction is a new row's business only where the
prereg allows one, and the prereg allows none — a wrong row is
graded as written.

Counting: the desk counts delivered eligible windows from the
landed rows (a window counts when both arms' reads are present;
final eligibility is the prereg's and the runner's to judge at
grade time — the desk's count is a transport count that fires
the freeze trigger). When the count reaches 200, the desk runs
the freeze on the landed file and the collection is complete,
whatever batch boundary it falls inside.

## 3. The format the grader consumes

Exactly the pinned runner's interchange format
(`agent-harness/test_runner.py`, sha256 `751049fb…`) — one JSON
object per line, both arms and all marks in the one file:

  {"window": "<id>", "ticker": "...", "window_start_ts": 0,
   "arm": "harness"|"control", "mark": "3min"|"7left",
   "side": "Over"|"Under"|null, "p_over": 0.0,
   "market_p_over": 0.0 (optional),
   "entry": true|false, "entry_ask": 0.0 (when entry),
   "text": "..."}

A read is required at every mark whether the arm acts or not
(the prereg's read discipline: side and probability, the read
text in the arm's own words, and the book action — enter one
contract at the mark's printed ask, or no entry). Rows the
runner cannot parse are not the desk's to fix: an unparseable
batch is rejected whole under §2's rule and re-sent.

The subject never supplies settlements, in any mode, ever.
Settlements enter only through the grading side, after the
freeze — the postdiction fence the whole rig stands on.

## 4. What this spec does not do

No prereg change (the prereg is never edited; this spec is a
delivery contract beside it, not an amendment). No bar moves:
paired harness-minus-control P&L one-sided 95% lower bound > 0
at ≥40 entries per arm, Brier ≤ market + 0.005, invented-number
rate under 2%. No grading happens under this spec — the desk
freezes at the count; grading waits for the freeze commit and
the settlement fetch, in the prereg's order. The 2026-12-14
stop stands: if the sample never completes, the run reports
NOT GRADEABLE: sample, and this spec's road is simply the thing
that was missing.

## 5. The ask, on the record

Issue #419 is the delivery issue: the lane declares its mode
there and, in ferry mode, posts its batches there. The first
batch — whatever reads exist today — is the next thing the run
needs from the lane. Everything downstream of it (the freeze,
the grade, the verdict) is already built and waiting.

## 6. The prompt strip (2026-12-06 — the Lawyer's ruling, fmr #730)

The Kalshi asks inside the replay prompts count as AI use of
Kalshi data, even for internal grading. No reads generation under
this spec — replay or live — sends a model a payload carrying
Kalshi price fields: the asks and the book mid are the named
fields. What is graded is what each post called: its side, its
timing, its reasoning.

The pipeline enforces the strip fail-closed, not by care: the
driver (`agent-harness/dry_run.py`) excludes both fields from the
visible rows and audits every payload before an arm sees it — a
payload carrying either field, at any depth, is refused. Any other
generation path used for this run must apply the same strip and
run the same audit, and show both on its delivery.

The driver's own book is not a payload: `entry_ask` and
`market_p_over` are still set driver-side from the archive rows by
house code, as the prereg's book requires. The strip governs what
a model is shown, never the house's own accounting.

Intake consequence: a batch whose generation cannot show the strip
and the audit applied does not count toward the sample, and the
freeze does not run on it. Zero batches have been delivered under
this spec to date; the 2026-12-14 stop is unchanged.
