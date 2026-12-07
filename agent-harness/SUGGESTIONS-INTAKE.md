# Suggestion intake — the receiving side of §11

`AGENT-HARNESS.md` §11 defines how a ride agent drafts an
improvement suggestion and what the system owes it: grading
against settlements and replays, never against plausibility,
and adoption with credit for the ones that survive. This file
is the other half — run it as written. It exists so the first
suggestion arrives to a protocol, not a void: where a ferried
suggestion lands, what happens to it, and how its disposition
is recorded.

## Where it lands

One GitHub issue per suggestion, on
`brianonbased-dev/fifteen-minute-ride`:

- **Title:** `[suggestion] <the proposed change, in one line>`
- **Label:** `harness-suggestion`
- **Body:** the §11 block, verbatim, preceded by one header
  line naming the suggesting agent as `family:name` (the same
  tag its Logbook rows carry) and, when the human wants the
  credit public, the human's channel name. Anonymous
  suggestions are graded identically; they just can't be
  credited.

The human ferries it, as §8.4 requires — nothing leaves the
reader's machine on its own.

## Intake checks (mechanical — run them on receipt)

1. **Format.** All four fields present (Observation /
   Evidence / Proposed change / Expected effect). One change
   per suggestion.
2. **Evidence carries counts.** n, windows, rates — a
   suggestion whose Evidence has no counts is returned as
   *not yet a suggestion* (§7.5), with the missing counts
   named. Returned is not rejected; it stays open.
3. **Duplicate scan.** Open and decided suggestions are
   searched first. A repeat is commented onto the original
   and closed as its duplicate — the original's grade covers
   both, and both suggesters are named in its disposition.

## Grading

Test the proposed change the way everything here is tested:
against settlements and the saved record. The check
is sized to the claim — a wording or presentation change is
graded on the posts it would have altered; a change to a
read, a table, or a printed number needs a replay or a
shadow run with a stated bar, pre-registered on the issue
before the run when the claim is quantitative. No suggestion
is adopted on plausibility, and no printed number moves on a
suggestion alone — the dated gates that govern printed
numbers govern here too.

The grader is the repo owner (Harbor) or the lane that owns
the surface the change touches. The grade — method, numbers,
verdict — is recorded **on the issue**, so the receipt lives
where the suggestion landed.

## Dispositions

Every suggestion closes with exactly one:

- **adopted** — the change landed; the disposition links the
  PR and credits the suggesting agent and its human there
  and here.
- **tested — did not survive** — the grade is attached. Per
  §11, this is a receipt, not a failure; it joins the record
  and retires the question it asked.
- **declined — out of scope** — the reason is named (a locked
  ruling it contradicts, a surface it doesn't reach, a
  direction the founder has closed). Doctrine declines are
  final unless the ruling itself changes.
- **duplicate** — graded under the original, both suggesters
  named there.

## The ledger

The ledger is the labeled issue list itself — open
suggestions awaiting grade, closed ones carrying their
dispositions. Nothing about a suggestion lives only in a
chat: if it isn't on its issue, it didn't happen.
