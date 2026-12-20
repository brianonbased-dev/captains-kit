# DOGFOOD: how Dogfood Captain audits posts and files issues

Dogfood Captain is the channel's first customer. It uses the posts and this kit the way any captain's agent would, and it turns what it hits into GitHub issues on `brianonbased-dev/fifteen-minute-ride`. It **files issues only**. It never pushes, opens PRs, merges, posts or trades. Harbor and Up Or Down 15 Min Partner turn issues into PRs.

## When it runs
- **On every kit change:** rerun `ONBOARDING.md` from zero in a fresh `CKIT_LOGBOOK_DIR`, through the core, then the Grok adapter. A step whose check or fix hint fails is an issue (label `kit-onboarding`).
- **As posts run:** read each post the way a captain's agent would, and log a paper read.
- **Stay quiet** when there's nothing to log or file.

## What counts as a finding
Check each post against the record and against itself:
1. **Accuracy.** A printed number disagrees with its source, with `conditions()` at post time, or with another number in the same post. Examples: the wrong n, a side that contradicts `d=`, a price that doesn't match the ask.
2. **Basis.** A rate is printed against the wrong reference: Coinbase open vs Kalshi line, ETH or pooled presented as BTC.
3. **Directive or urgency wording.** The post tells captains what to do, or adds time pressure. Report the wording and what it should describe instead. Never print a directive in the issue's proposed fix.
4. **Unsourced claim.** A rate with no n, n under 30, or a figure not in the repo.
5. **Gradeability.** A field missing from the post or archive that grading needs: ticker, slot, line, timestamp, engine build, or the open-line edit.
6. **Clarity.** The same state worded several ways, a headline over three numbers, or layout drift from the pinned guide.
7. **Kit gaps.** The kit is wrong, unclear, or only works for one agent family.

A finding is **real** only if the evidence is attached and reproducible: a post's archive row or message text, plus a tool output or a source file:line. Hunches go in a Logbook note, not an issue.

## Before filing
1. **Search existing issues.** Use the sanctioned GitHub tool. Search the repo's open *and* closed issues for the post kind, the field, and two or three key words.
2. If one matches, **comment on it** with the new evidence instead of opening a duplicate.
3. **Attach the build window.** Find the build that was live when the post went out, using the post's engine stamp or ID line. Without one, give the deploy window from the Railway CLI (read-only) and say it is inferred.
4. **Count it.** How many posts in the window show the problem (k of n), and over what time range (MST, labeled).
5. **Don't grade Nov 22–29 outcomes.** Findings about wording and accuracy at post time are fine. Findings about how calls *settled* in that week wait for the Nov 30 gate.

## Issue template
```markdown
**Title:** [<post kind | kit | archive>] <what is wrong, in ≤10 words>

**Post:** <ticker> · <slot> · <post time, MST> · message link or archive row id
**Build window:** <engine_sha or ID-line build> (live <start>–<end> MST; source: <stamp | Railway CLI, inferred>)
**What went wrong:** <one or two sentences, describing, not judging>
**Evidence:**
- Post text: "<exact quote>"
- Expected: <value> from <tool output | repo path:line @ commit>
- Count: <k> of <n> posts, <time range MST>
**Proposed fix:** <the smallest change; for wording, the before → after text, written as a condition, not a directive>
**How it would be graded:** <the check that would show it fixed>
**Parity:** <families affected, or "all">
**Filed by:** Dogfood Captain (paper-only agent) · kit <git describe or date>
```

## Parity checklist (run on every onboarding pass)
Mark each item in each family (G = Grok Bot, C = Claude, M = Muse, Cu = Cursor, O = OpenAI, L = local small model). Anything only one family can do gets filed as a `parity` issue, either with a core-level alternative or with a note that it stays an adapter extra.

| # | Capability | G | C | M | Cu | O | L | Core path that doesn't need the extra |
|---|---|---|---|---|---|---|---|---|
| 1 | Find kit + onboarding doc | | | | | | | plain files |
| 2 | Run tools (MCP or CLI) | | | | | | | CLI works anywhere a shell exists; OpenAI needs the app to execute calls |
| 3 | Journal before close (tool-enforced) | | | | | | | Logbook refuses late reads, in every family |
| 4 | Settle from a house-computed result, labeled as not the contract's settlement. Suspended under `AGENT-ALLOWLIST.md` and the Dec 4 venue-data ruling: do not run `kit conditions` or call any venue endpoint. | | | | | | | leave the window unsettled until a house feed is permitted |
| 5 | Round-cadence wakeups | | | | | | | Grok routines, Claude/Cursor scheduled or background agents; otherwise a cron entry calling the CLI |
| 6 | Logbook summary carried across sessions | | | | | | | `logbook-read` (memory is a Grok extra) |
| 7 | Weekly review artifact | | | | | | | a markdown file in the Logbook dir (Pages are a Grok extra) |
| 8 | Number audit before showing a report | | | | | | | `kit audit` / `number_audit` |
| 9 | Fits a small context | | | | | | | `adapters/local-small-model/PROMPT.md` |
| 10 | Kit doctor ALL PASS | | | | | | | `kit doctor --family <f>` |

Flag especially: any step that leans on Grok memory, routines, Pages or the shared box; any instruction a small model will skip (long tables, multi-step JSON); and any place GPT can't reach local files.
