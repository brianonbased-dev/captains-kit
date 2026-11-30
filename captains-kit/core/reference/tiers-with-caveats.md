# Tiers, with caveats

_Data: `core/data/tier_rates.json` → `calls/guide/HOW-WE-PLAY.md`:49-52, `research/nov29-regrades-prereg-2026-11-21.md` §1, `research/bot-output-audit-2026-11-21/report.md`, `calls/poster/forecast.py`:47-50, `calls/poster/art.py`:188, 229-233 (retirements). These are held-out measurements (May 2 – Nov 16, 2026), not promises._

| Glance | Printed rate | n | Caveat |
|---|---|---|---|
| OVER/UNDER STRONG, 7left | 96.8% | 1,266 | Measured on the probability threshold alone. The live tier also passes chop and cushion gates, and **the gated tier's own rate has never been measured**. Its live record is too thin to quote. It is re-measured at the Nov 30 gate. Treat it as a historical headline. |
| STRONG, 3min | 93.3% | 104 | **Retired from print on Nov 21; the channel no longer quotes it** (PR #107 / issue #99, commit 81bd437: `calls/poster/art.py`:188, 229-233, "does not hold on the fuller record"). Kept as record, not re-scored, and not for quoting; `kit audit` flags it in a draft. Same threshold-only basis; the source called it thin. Final handling settled by the Nov 25 re-score (landed 2026-11-26, summary on issue #172): the retirement is confirmed — kept as record, not for quoting. |
| OVER/UNDER, 3min | 90.3% | 299 | |
| OVER/UNDER, 7left | 93.2% | 2,847 | |
| LEADS (pooled) | 86% | 526 posts across 237 rounds | The Nov 18–21 archive recheck read 86.1% (n=546). By slot, in-sample: 3min 64/92 (69.6%), 10left 99/122, 7left 95/108, 2left 192/199. 3min LEADS is describe-only. |
| COIN TOSS (shaded) | 57.1% | 4,000 | Measured on near-line rounds only. The label covers a broader set: Nov 18–21 shaded tosses won 386/617 (62.6%), and 433 tossed rows where the engine already had ≥ 60% held 69.3%. Label scope is graded in shadow and decided Nov 30. |

## How to use a tier
- A tier is a track record for a population of posts. It is not a probability for this window. The window's own distance, clock and price come first (`flip-and-seam-tables.md`).
- When the glance and the numbers disagree, the numbers win, and say why.
- A read can step down a tier when momentum pushes against it.
- **A high hit rate is not a profit.** A 93.2% tier priced at 95¢ loses money after fees (`fees-and-the-99c-trap.md`). Tier rates and prices together are the whole picture, and the market is priced on the same tape.
- Live grading of the Nov 22–29 window is reserved for the Nov 30 gate. The kit does not grade or quote those outcomes.
