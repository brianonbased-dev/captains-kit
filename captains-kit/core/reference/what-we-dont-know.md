# What we don't know

The kit's open questions, so no agent fills them with invented precision.

- **Whether any directional edge exists at 15 minutes.** None has been measured: 0 of 8,773 profit paths survived, and no arm beat the fair price across 15,918 forecasts (AI-read arms scored Brier 0.195/0.207 vs the fair price's 0.182). The 8,773 result is research-phase; the frozen Nov 21–29 shadow grade is still pending.
- **The gated STRONG tier's live rate.** The Nov 29 gate regrade (§1) found the gated tier fired 22 times — INSUFFICIENT; it has no rate of its own and is never cited. The printed STRONG rate is the stepped-down basis: 95.4% (144/151).
- **STRONG at 3min.** The engine retired its 93.3% (n=104) from print on Nov 21 (PR #107, issue #99): it does not hold on the fuller record, and no replacement rate exists. The kit keeps the row as record, labeled retired, and does not quote it. The Nov 25 re-score landed 2026-11-26 (summary on issue #172) and confirmed the retirement as the final handling: the row stays as record, never as a live rate.
- **The "market closer ~70% late" figure.** The study's data, exact rate and n were never recovered. The nearest local measurement answers a different question: Kalshi mid vs settlement, 168/251 = 66.9%. **The kit does not quote ~70% as a rate.** The pinned guide dropped it in the 2026-11-23 re-issue, and Papers' Nov 25 re-score (landed 2026-11-26, issue #172) confirmed it unsourced: the rate clause was dropped from the channel's live surfaces (book, grader, harness) in the re-score batch.
- **The split rule's 230-round count in the repo** (issue #184). Papers' Nov 25 re-score (landed 2026-11-26, issue #172) overturned the census count finding: 230 is correct — it is the number of distinct rounds behind the 285 test observations in Papers' paired regrade (−1.76¢ [−4.51, +0.87], n_rounds=230). The only open item is the receipt itself: the regrade file (`ITEM2-split.md`) is still not in the repo. The repo's study prints observations (n=285 test, n=971 full), not rounds. See `mindset-discipline.md`.
- **BTC flip-grid cells.** The grid is ETH. BTC is published only for the 3-minutes-left row.
- **A full line-basis grid.** The line table (`line_direction.json`, issue #183) has 329 BTC rounds over four days and rows only at the poster's marks (12, 10, 7, 2 minutes left). The repo has no minute-by-minute price path for rounds with a known Kalshi strike: the Coinbase 1m caches end 2026-10-30, and `kalshi-rounds.json` (Nov 8–16) has strikes and results but no spot path. There are no ETH Kalshi rounds in the repo. Rounds from Nov 22 on are frozen until Nov 30.
- **Per-cell n for the BTC 3-minute cross-check row.** `research/distance-from-even.md` doesn't print it.
- **Exact n for flip cells**: resolved 2026-11-22 (issue #149, PRs #153/#154). Every quoted cell carries its exact n. Cells the source suppresses (n < 100) stay unquoted and return null.
- **Per-asset seam n**: resolved 2026-11-22 (issue #150, PRs #156/#154). `btc_n` and `eth_n` are exact for every band and come back with each lookup.
- **Walls (pulled, eaten, held).** A single verified window. The general claims are ungraded until after Nov 30, including the pull-and-price question pre-registered Nov 22.
- **The telescope, travel gauges, gold, polarization.** Each measured as description, not direction. RSI agreement adds nothing beyond the engine and market, and flow bands showed zero signal beyond the read's probability (n=1,183).
- **The temperature gauge and pattern clocks.** A gauge of how stretched a run is, not a timing signal. Ungraded.
- **The Nov 22–29 window.** Reserved for pre-registered grades (cone, tiers, toss scope, profit-path shadow, harness test). The kit neither grades nor quotes these outcomes before Nov 30.
- **Whether the harness or kit helps an agent at all.** That is what the Nov 30 harness test and this kit's own grading (`../../GRADING.md`) exist to find out.
- **The harness's old "$10+ spike"** (issue #151). That was an ETH figure: a one-minute move over 0.45%, about $10 at ETH's price and about $270 on BTC near $60,000. The kit quotes only the percentage version (`mindset-discipline.md`, `data/record.json` `spike_reversal`). The harness text was corrected in PR #155.

If a number isn't in `core/data/`, the record doesn't have it yet. Say so.
