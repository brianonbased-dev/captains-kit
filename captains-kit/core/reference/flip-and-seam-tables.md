# Flip and seam tables: basis first

_Data: `core/data/flip_grid.json`, `core/data/line_direction.json`, `core/data/seam_bands.json`. Tools: `flip_lookup`, `line_lookup` (CLI: `kit flip --basis line`), `seam_lookup`. Basis labels follow the PR #137 review, finding 5._

**Read the basis before the number.** Only the line table is a BTC rate against the Kalshi strike, and it is small. Every lookup prints its `basis_label`.

| Table | Asset | Reference | Settlement proxy | n |
|---|---|---|---|---|
| Flip grid | **ETH only** (ETH-USD) | distance from the **Coinbase window open**, % of price | Coinbase close vs open | 17,424 windows |
| Line table | **BTC only** (KXBTC15M) | distance from the **Kalshi strike**, % of the strike | official settlement (next round's strike) | 329 rounds |
| Seam bands | **BTC+ETH pooled** | prior close vs its own Coinbase open | next close vs its own open | 34,814 pairs |

## Flip grid: P(window closes on the other side of its open). basis: Coinbase open
ETH-USD Coinbase 1m candles, 2026-05-02 → 2026-10-30. Cells with n<100 are not read (—). Every quoted cell carries its exact n (printed in the source since PR #153, closing the kit half of #149).

| Min left | 0–0.1% | 0.1–0.25% | 0.25–0.5% | 0.5–0.75% | 0.75–1.25% |
|---|---|---|---|---|---|
| 14 | 42.0% (n=15,130) | 30.1% (n=1,906) | 19.5% (n=215) | — | — |
| 13 | 39.9% (n=13,573) | 25.8% (n=3,148) | 15.3% (n=524) | — | — |
| 12 | 37.4% (n=12,441) | 23.4% (n=3,969) | 13.7% (n=798) | 12.4% (n=121) | — |
| 10 | 35.9% (n=11,009) | 18.7% (n=4,843) | 10.9% (n=1,247) | 2.7% (n=187) | — |
| 8 | 32.5% (n=10,050) | 14.1% (n=5,249) | 6.3% (n=1,648) | 2.6% (n=302) | 0.9% (n=114) |
| 5 | 27.7% (n=9,076) | 8.3% (n=5,623) | 2.8% (n=2,049) | 0.2% (n=400) | 0.0% (n=181) |
| 3 | 23.0% (n=8,619) | 4.2% (n=5,751) | 0.7% (n=2,301) | 0.4% (n=457) | 0.0% (n=205) |
| 2 | 19.0% (n=8,392) | 2.2% (n=5,809) | 0.3% (n=2,386) | 0.0% (n=495) | 0.4% (n=249) |
| 1 | 13.5% (n=8,317) | 0.7% (n=5,809) | 0.1% (n=2,391) | 0.0% (n=550) | 0.0% (n=245) |

- **BTC:** no cell above is a BTC measurement. The distance-from-even study measured the same law in BTC (17,427 windows) with near-identical curves. Only its 3-minutes-left row is published per asset, and that row's per-cell n is not printed. At 0.25–0.5%, both ETH and BTC read 0.7%; on the line (0–0.05%), BTC reads 29.6% and ETH 31.7%.
- **Line vs open:** the open usually sits near the line, but they are different numbers, and no live tool here supplies either one. Suspended under `AGENT-ALLOWLIST.md` and the Dec 4 venue-data ruling: do not run `kit conditions` or call any venue endpoint. Work from the channel post you were given, or sit out. Settle only from a house-computed result once the house feed is permitted; until then leave the window unsettled in the Logbook.
- Between rows, `flip_lookup` uses the next row **up** (more time left, more flip), which is the conservative side.
- On the line is never dead: 13.5% still flip with 1 minute left. Distance is what kills a flip.
- Early color is a weak hold. The side price is on after minute 1 finishes opposite 40.3% of the time (n=17,290), and 23.7% at minute 7 (n=17,390).

## Line table: P(round settles on the side it is on now). basis: Kalshi strike
BTC rounds closing 2026-11-18 11:00 → 2026-11-21 23:30 MST, all before the 2026-11-22 00:00 MST cutoff (Nov 22–29 is frozen). Source: `research/line-direction-2026-11-22/` (builder, inputs, table; issue #183). Distance = |Coinbase spot − strike| / strike. Settlement is official: the next round's strike is the same 60-second BRTI average that settles this one. That identity held on all 731 checkable pairs in `kalshi-rounds.json` and on 51 of 51 archived settled sides. Cells with n<30 read "too few to quote" (—).

| Min left (mark) | 0–0.05% | 0.05–0.1% | 0.1–0.25% | 0.25–0.5% | 0.5–0.75% |
|---|---|---|---|---|---|
| 12 (3min) | 61.8% (n=89) | 61.4% (n=57) | 62.4% (n=117) | 79.6% (n=49) | — |
| 10 (10left) | 47.9% (n=73) | 55.2% (n=67) | 67.9% (n=109) | 90.9% (n=55) | — |
| 7 (7left) | 58.5% (n=65) | 72.4% (n=58) | 80.7% (n=109) | 94.3% (n=70) | — |
| 2 (2left) | 73.3% (n=60) | 87.5% (n=56) | 94.1% (n=102) | 100.0% (n=66) | 100.0% (n=30) |

- **Rows are the poster's marks only (12, 10, 7, 2 minutes left).** The repo has no minute-by-minute price path for any round with a known strike, so there is no 3-, 5- or 1-minute row. `line_lookup` uses the next mark up, which is the conservative side. At 3 minutes left that means the 7-minute row. So there is no line-basis read for the open post: the first three minutes of a round (15 down to 12 minutes left) have no line table row, and a read that needs the line basis waits until 3 minutes in (12 minutes left).
- **Against the open grid at 2 minutes left:** at 0.1–0.25% the open grid flips 2.2% (n=5,809) and the line table holds 94.1% (n=102). At 0.25–0.5% it's 0.3% flip (n=2,386) vs 100.0% hold (n=66). Near the reference and earlier in the round, the line table holds less often. At 12 minutes left and 0.1–0.25%, the open grid flips 23.4% and the line table holds 62.4% (n=117). The samples differ (asset, months, size), so read this as a reason to quote the line cell with its n, not as a measured gap.
- Each cell has a Wilson 95% interval in the data (`ci95_pct`). The cells near n=50 span about 20 points.

## Seam bands: next window's Over rate
Pooled BTC+ETH. Each close is measured against its own Coinbase window open (research `next-round-outlook-2026-11-20.md`).

| Previous close vs its open | Pooled Over | n | BTC only | ETH only |
|---|---|---|---|---|
| ≤ -0.50% | 57.0% | 702 | 56.6% (n=226) | 57.1% (n=476) |
| -0.50..-0.25% | 54.4% | 2,093 | 53.9% (n=907) | 54.7% (n=1,186) |
| -0.25..-0.10% | 52.1% | 5,622 | 52.1% (n=2,699) | 52.0% (n=2,923) |
| -0.10..+0.10% | 48.8% (coin flip) | 18,026 | 48.9% (n=9,804) | 48.8% (n=8,222) |
| +0.10..+0.25% | 47.6% | 5,514 | 46.9% (n=2,633) | 48.2% (n=2,881) |
| +0.25..+0.50% | 47.0% | 2,152 | 47.1% (n=901) | 46.9% (n=1,251) |
| ≥ +0.50% | 48.1% | 705 | **50.0% (n=240): coin flip** | 47.1% (n=465) |

- Per-asset n is exact for every band (printed in the source since PR #156, #150). Each band's BTC n + ETH n equals its pooled n. The BTC extremes are thin (226 and 240), but still above the kit's n≥30 floor.
- One BTC cell is disclosed in the source: the −0.25..−0.10% BTC rate is printed 52.1%, and a later recompute read 52.2% on the same n (see the source file). The kit carries the printed figure.
- **BTC ≥ +0.50% is a coin flip.** The older claim that BTC falls after a big up close did not reproduce under any definition. The source says to print only rates that reproduce.
- The two extreme bands hold about 4% of pairs. This is a prior at the open, weather, not an edge. The window's own tape takes over.
