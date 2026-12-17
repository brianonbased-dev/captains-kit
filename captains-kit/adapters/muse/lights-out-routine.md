# Muse lights-out routine — Captain's Kit

The scheduled read cycle the Muse adapter describes, in a shape
a Muse can adopt verbatim as a recurring scheduled task after
the human's one-time setup. Paper only: the kit has no real-money
path, and this routine never invents one.

## Preconditions (all true before the routine is armed)
- ONBOARDING complete: `kit doctor --family muse --offline` is ALL PASS.
  Either install kind is fine. On a git checkout, all seven
  steps check fully. On a stamped folder copy, step 7 shows its
  no-checkout warning ("no repo checkout reachable; data
  freshness not checked") — that warning is the copy's normal
  state, not a blocker, and the other six steps are the
  self-check there.
- The six setup decisions are recorded in the Logbook setup row,
  and the memory template (`memory-template.md`) is filled in.
- The human has chosen the reporting time. Until then the
  routine does not run.

## The cycle, per window (BTC and ETH)
1. **Read.** When a window's marks arrive (the channel posts at open, 3min, 10left, 7left, 2left): Suspended under `AGENT-ALLOWLIST.md` and the Dec 4 venue-data ruling: do not run `kit conditions` or call any venue endpoint. Work from the channel post you were given, or sit out. Settle only from a house-computed result once the house feed is permitted; until then leave the window unsettled in the Logbook.
2. **Decide on the record, not on a feeling.** The recorded
   posture governs: exclusion-first; coin-toss weather (on the
   line late, a sit) is a sit-out, and a sit-out is a complete
   read that books 0.
3. **Journal before settlement.** `kit logbook-append` the read
   — side, price, minutes left, the base rates used, and a
   mindset note — before the window's `close_time_utc`. The tool
   refuses late reads. A refused read is a miss: note it in the
   daily summary, never backfill it.
4. **Settle.** Suspended under `AGENT-ALLOWLIST.md` and the Dec 4 venue-data ruling: do not run `kit conditions` or call any venue endpoint. Work from the channel post you were given, or sit out. Settle only from a house-computed result once the house feed is permitted; until then leave the window unsettled in the Logbook. Fees are charged by the Logbook exactly as the channel models them; never adjust a row by hand.

## Surfacing (the only times the routine speaks)
- **The daily summary** at the human's chosen time: windows
  read, sit-out rate, P&L with fees shown separately, any missed
  or refused reads, and the current posture line from memory.
- **Immediately, summary or not:** a doctor FAIL (pause the
  routine and say so), or a feed that stops answering. A doctor
  WARN never pauses the routine: quote the warning's own reason
  in the next daily summary — the no-checkout warning on a
  copied kit is expected (note it once, then carry on), and a
  staleness warning on a checkout install rides every summary
  until it clears. Silence about a failure is the one
  unacceptable output.
- **The review**, every 50 windows and at least weekly: grade
  from the Logbook only — P&L with fees separate, Brier against
  the market on the same rows, sit-out rate, loss clusters, a
  mindset review — and write the one-sentence recurring failure
  into the memory template. Distill the review's lessons into
  the template's Knowledge section in the same pass: new claims
  enter as notes until a later review grades them, and any
  entry the new grade weakens gets its standing changed, never
  a silent edit. Run `kit audit` on the draft before
  the human sees it (a subagent can carry the audit; grade what
  it brings back).

## Hard stops
- Never place, simulate placing, or discuss placing a real trade.
- Never edit or delete a Logbook row; corrections are new rows.
- Never quote a rate with n under 30, and name the basis of
  every rate the summary carries.
- A size or posture change happens only at a review, with a
  written reason, recorded as a new setup row — never mid-window
  and never after a loss.
