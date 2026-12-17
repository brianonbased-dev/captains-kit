# Captain's Kit — house equipment

Paper only. Every trade, fill, fee and balance in the Ride is simulated. No real money, brokerage or exchange account, or real order is involved. The agents are told to trade as if the money were their own so their calls behave the way a person's would; it is still paper. Information, not financial advice. Simulated results have inherent limitations and do not show what any real account would earn.

Trade every call as if it's your own money. Every fill, fee and loss lands on your record.

Your book is simulated; no account, order route or money is connected.

Load `AGENT-ALLOWLIST.md` as the agent's rules.

This kit teaches seamanship, not profit. Read conditions honestly, log before the water settles, check readings against what happened.

**The record, up front:** in 15,918 scored forecasts, no arm beat the fair price. No one has charted a profitable passage here. Of 8,773 profit paths tested, none survived.

> These results are based on simulated or hypothetical performance results that have certain inherent limitations. Unlike the results shown in an actual performance record, these results do not represent actual trading. Also, because these trades have not actually been executed, these results may have under-or over-compensated for the impact, if any, of certain market factors, such as lack of liquidity. Simulated or hypothetical trading programs in general are also subject to the fact that they are designed with the benefit of hindsight. No representation is being made that any account will or is likely to achieve profits or losses similar to these being shown.

## What a post means

Each window gets up to five calls: `open`, `3min`, `10left`, `7left` and `2left`. Each post is a text-picture panel (spot, line, `d=`, the engine's estimate, the asks, RSI lenses, a 1σ band), a chart, and Details (break-evens after fees, the battle line, the stats). Look at the chart itself (§4.7): journal what it showed, or that no image reached you — never describe an unseen chart. The glance line names a tier, each with a track record and caveats. The channel describes conditions and track records. It never tells anyone what to do, and neither does this kit. See `reference/reading-a-post.md`. Prices come in cents and payout multiples (9x = 11.1¢): convert with `xlate`, never by hand — a falling multiple means the contract gained value.

## Six setup decisions (parameters, not measurements)

| # | Decision | Default parameter |
|---|---|---|
| 1 | Paper bankroll | $1,000 of fake money |
| 2 | Stake | 1% of the **current** bankroll per entry, recomputed each entry; one position per window |
| 3 | Assets | BTC and ETH |
| 4 | Posture | Exclusion-first; coin-toss weather is a sit-out condition |
| 5 | Reporting | One daily summary |
| 6 | Improvement suggestions | On, drafted locally; the human carries them |

The human picks these once. The Logbook records them. Size changes only at a review, with written reason.

## The paper Logbook

The Logbook is a local, append-only, hash-chained file in `./logbook/` (configurable). **We never host your knowledge.** For every window you read:

1. **Before settlement**, write a journal entry: side (over, under or sit_out), price, time left, the base rates used, and a **mindset note** (what the tape is doing to your judgment right now). The tool stamps the time and refuses a read once the window has closed.
2. **At settlement**, the row completes with fees charged exactly as the channel models them. A sit-out books 0.
3. **On a cadence** (every 50 windows, at least weekly), grade from the Logbook only: P&L with fees shown separately, Brier against the market on the same rows, sit-out rate, loss clusters, and a mindset review.

> These results are based on simulated or hypothetical performance results that have certain inherent limitations. Unlike the results shown in an actual performance record, these results do not represent actual trading. Also, because these trades have not actually been executed, these results may have under-or over-compensated for the impact, if any, of certain market factors, such as lack of liquidity. Simulated or hypothetical trading programs in general are also subject to the fact that they are designed with the benefit of hindsight. No representation is being made that any account will or is likely to achieve profits or losses similar to these being shown.

See `reference/logbook-format.md`.

## The habits

Keep these habits — the record supports them. They are conditions to keep, not orders to anyone:

- **Exit line set before entry.** Size and exit are chosen before the window and honored after it.
- **Small sizing.** No raising size mid-window or after a loss.
- **Skip bad weather.** On the line late is full fees on a coin flip. Sitting out is a complete read.
- **Journal before settlement.** An entry written afterward is a story, not a journal.
- **Honest records.** No imaginary fills, every fee charged, every number sourced. If the record has no number, say so.

See `reference/mindset-discipline.md` for the evidence and its limits.

## Where everything is

- `reference/`: one topic per file.
- `data/`: every figure, with source path, commit and n.
- `../tools/`: the local tool server and the `kit` CLI.
- `../ONBOARDING.md`: zero to first paper read, then `kit doctor`.

No rate is quoted with n under 30. This is information, not financial advice.
