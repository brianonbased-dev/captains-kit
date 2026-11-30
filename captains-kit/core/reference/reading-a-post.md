# Reading a post

_Source: `agent-harness/AGENT-HARNESS.md` §3–4 (main `de42816`); post layout per PRs #135, #136 and #142. Layout changes often, so check the build. Dogfood Captain files layout drift (see `../../DOGFOOD.md`)._

## The game
- Each round is a 15-minute window on Kalshi's `KXBTC15M` (BTC) or `KXETH15M` (ETH) market.
- **The line** is the price to beat, Kalshi's `floor_strike`. It is posted seconds after the open.
- Settlement uses the **60-second average of CF Benchmarks' BRTI** before the close. Over wins at or above the line; Under wins below it. Coinbase spot near the line late is not the settlement.
- A contract pays $1. Its payout multiple is 100 ÷ price in cents: 50¢ pays 2x and 25¢ pays 4x.

## The five calls
| Post | When | What it carries |
|---|---|---|
| `open` | seconds in | the line, the open projection, the seam outlook (`flip-and-seam-tables.md`) |
| `3min` | ~3 min in | first full read against the line |
| `10left` | 10 min left | mid-window read |
| `7left` | 7 min left | late read; STRONG prints here and at 3min |
| `2left` | ~2 min left | last read; Details name where the next line forms |

- **Estimated open.** The open can post *before* Kalshi's line lands. Its Details then say "Official line not posted yet", and the post is edited when the line arrives. An estimated open's numbers are not a line. `conditions()` reports `line_posted: false` in that state.
- **Dead sit.** When price parks on the line, mid calls can be held instead of posted. A quiet channel mid-window is information, not an outage.

## The panel, field by field
```
▲ OVER LEADS
px    spot=60959 line=60846 d=+113
odds  est=O75/U25 ask=O78/U23
rsi   1m=56↗ 3m=59↗ 5m=54↗ 15m=55↗ 1h=59↗
proj  1σ 60788–61129 · flip<60846
```
- **Glance:** the side (`▲`/`▼`) plus the tier (`tiers-with-caveats.md`). A sideless `COIN TOSS` invents no side.
- **`px`:** `d=` is spot minus line in dollars, the number settlement turns on. The flip grid keys on a *different* reference, distance from the Coinbase window **open** as a % of price. `conditions()` returns both.
- **`odds`:** `est=` is the engine's probability of Over, written in cents. `ask=` is the Kalshi ask per side. The panel never subtracts them. The after-fee comparison lives in Details (`fees-and-the-99c-trap.md`).
- **`rsi`:** the telescope. It describes the tape and does not predict (`what-we-dont-know.md`). With the slope flag off, an arrow means RSI is above or below 50, not that RSI is rising.
- **`proj`:** the 1σ band = spot ± σ₁ₘ × √(minutes left). It is a distance yardstick, not a forecast. `flip<X` means spot is above the line and the outcome flips if price finishes below X.

## The chart

The panel is the post as flat numbers; the chart is the same
window as relationships, and the two are not the same
information. Look at the chart before you write your read
(the full protocol is the harness's §4.7): where spot sits
inside the gold geometry lines; whether the dotted book
walls sit apart from those lines or stacked on one — a
stack is two independent systems naming one level, a fact
to record, never a direction; how the candles are forming;
the telescope strip; the cone against price. Write what
you saw into the read's note, before settlement. If no
image reaches you — a text-only surface or model — work
the numbers and say so in the note. Never describe a
chart you did not see.

## Details
- Per side: the ask, the multiple, and the **break-even after fees** (the lowest whole-cent exit that nets ≥ 0).
- A cheap-after-fees judgment appears only when the arithmetic supports it.
- The battle line: each side's ask against its open and its peak, plus crossings. This is narration, not direction.
- News, the stats behind the read (each with its n), and on the 2left post, the next line.

## The receipts
- The pinned guide (`calls/guide/HOW-WE-PLAY.md`), the daily scorecard, and the archive (`data-backup` snapshots) are public. Any claim here can be checked against the record.
- Each post carries an ID line (ticker, slot, line, timestamp, engine build) from PR #142 on. Log it with every read.
