# Tiers, with caveats

_Data: `core/data/tier_rates.json` → `calls/guide/HOW-WE-PLAY.md`:49-52, `research/nov29-regrades-prereg-2026-11-21.md` §1, regraded in `reports/gates/2026-11-29-regrades.md` §1 and §4 (PR #449), `research/bot-output-audit-2026-11-21/report.md`, `calls/poster/forecast.py`:47-50, `calls/poster/art.py`:188, 229-233 (retirements). These are held-out measurements (May 2 – Nov 16, 2026), not promises._

| Glance | Printed rate | n | Caveat |
|---|---|---|---|
| OVER/UNDER STRONG, 7left | 95.4% | 151 | Stepped-down basis (Nov 29 gate regrades §1, PR #449): p ≥ 0.97 alone stepped down to LEADS — 144/151 = 95.4%, Wilson 95% [90.5, 97.8], Nov 22–30 live record. The 96.8% citation (n=1,266) is retired from print (Dec 1) — it was the probability threshold alone; never pair it with this rate. The live tier also passes chop and cushion gates, and **the gated tier's own rate is INSUFFICIENT (22 firings) and is never cited**. |
| STRONG, 3min | 93.3% | 104 | **Retired from print on Nov 21; the channel no longer quotes it** (PR #107 / issue #99, commit 81bd437: `calls/poster/art.py`:188, 229-233, "does not hold on the fuller record"). Kept as record, not re-scored, and not for quoting; `kit audit` flags it in a draft. Same threshold-only basis; the source called it thin. Final handling settled by the Nov 25 re-score (landed 2026-11-26, summary on issue #172): the retirement is confirmed — kept as record, not for quoting. |
| OVER/UNDER, 3min | 90.3% | 299 | |
| OVER/UNDER, 7left | 93.2% | 2,847 | |
| LEADS (by slot) | 76.3% / 82.5% / 88.8% / 95.8% | 224 / 365 / 304 / 571 | Per-slot measured rates at the Nov 29 gate (regrades §4, PR #449), primary window Nov 22–30: 3min 76.3% (n=224), 10left 82.5% (n=365), 7left 88.8% (n=304), 2left 95.8% (n=571). The pooled 86% (526 posts across 237 rounds) is retired from print (Dec 1, superseded by the per-slot rates) and is not quoted. |
| COIN TOSS (shaded) | 57.1% | 4,000 | Measured on near-line rounds only. The label covers a broader set: Nov 18–21 shaded tosses won 386/617 (62.6%), and 433 tossed rows where the engine already had ≥ 60% held 69.3%. Label scope is graded in shadow and decided Nov 30. |

## How to use a tier
- A tier is a track record for a population of posts. It is not a probability for this window. The window's own distance, clock and price come first (`flip-and-seam-tables.md`).
- When the glance and the numbers disagree, the numbers win, and say why.
- A read can step down a tier when momentum pushes against it.
- **A high hit rate is not a profit.** A 93.2% tier priced at 95¢ loses money after fees (`fees-and-the-99c-trap.md`). Tier rates and prices together are the whole picture, and the market is priced on the same tape.
- The Nov 22–30 window was graded at the Nov 29 gate (`reports/gates/2026-11-29-regrades.md`); the STRONG and LEADS rows above quote that grade. Later windows are not graded or quoted here until a gate re-measures them.
