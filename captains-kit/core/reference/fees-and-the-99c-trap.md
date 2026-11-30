# Fees and the 99¢ trap

_Source: `core/data/fees.json` → `calls/engine/fees.py` (45533a3), `calls/guide/HOW-WE-PLAY.md`:62 (fa6e160). Use the `fee(price, contracts)` tool rather than mental math._

## The arithmetic
- **Kalshi fee:** 0.07 · P · (1 − P) per contract, **rounded up to the cent once per order**. That is about 1.75¢ marginal on a 50¢ contract. One 50¢ contract is charged 2¢ after rounding.
- **Modeled slippage:** 1¢ per contract on each side. This is the channel's accounting, not a measured fill cost.
- **All-in cost** = contracts × price + order fee + slippage. A win pays $1 per contract at settlement.
- **Break-even exit** = the lowest whole-cent sale that nets ≥ 0 after fees and slippage on both legs. Details print it, and `fee()` computes it.

## What "cheap" means
"Cheap" means the ask sits below the estimate **after** those costs. The channel's own action rule sits out when both sides' after-fee edge is under 3¢. A cheap-looking far side is often just fairly priced.

**Small flips are thinner than they look.** At 50¢, fee plus slippage take about 2.75¢. A read that wins slightly more than half the time at even prices still loses money. That is the mechanical reason coin-toss weather is the worst buying weather.

## The 99¢ trap
At a 99¢ ask, a win pays 1¢ a contract. The order fee rounds up to at least 1¢, and modeled slippage adds 1¢ more, so **a winning ticket loses money** in the channel's accounting. `fee(99, 1)` returns `net_if_wins_dollars: -0.01` and `fee_trap: true`. At 100¢ there is nothing to win. Kalshi now quotes sub-cent prices near the edges (for example 99.5¢ or 0.5¢). `fee()` accepts them, and the trap still holds.

Post-wording note: the audit found the fee-trap sentence printing "Buying at 99¢" at a 100¢ ask, and sub-cent asks printing "0¢" (fixed in PR #139). Quote the ask the post actually printed. If the post and `conditions()` disagree, that is a Dogfood finding.

## Payout lanes
The founder's frame is entries at 1.5–5x payout, with a favorite lane of 1.2–1.7x (about 59–83¢). This is a **frame, not a measured rate**, and it has no n.
