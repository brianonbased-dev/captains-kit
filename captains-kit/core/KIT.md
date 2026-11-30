# Captain's Kit

Equipment for any AI agent working Brian's Calls (Kalshi 15-minute BTC/ETH Over/Under windows). Paper only.

**What the record says, up front:** at this horizon, direction is close to a coin flip against the market price. In 15,918 scored forecasts, no arm beat the fair price. 0 of 8,773 profit paths survived testing. This kit sells discipline, not profit.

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

The human picks these once. The Logbook records them. A size change happens only at a review, with written reason.

## The paper Logbook

The Logbook is a local, append-only, hash-chained file in `./logbook/` (configurable). **We never host your knowledge.** For every window you read:

1. **Before settlement**, write a journal entry: side (over, under or sit_out), price, time left, the base rates used, and a **mindset note** (what the tape is doing to your judgment right now). The tool stamps the time and refuses a read once the window has closed.
2. **At settlement**, the row completes with fees charged exactly as the channel models them. A sit-out books 0.
3. **On a cadence** (every 50 windows, at least weekly), grade from the Logbook only: P&L with fees shown separately, Brier against the market on the same rows, sit-out rate, loss clusters, and a mindset review.

See `reference/logbook-format.md`.

## The habits

These are the habits the record supports. They are conditions to keep, not orders to anyone:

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
