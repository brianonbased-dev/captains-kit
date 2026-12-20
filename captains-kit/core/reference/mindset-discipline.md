# Mindset and discipline: the evidence and its limits

_The habits successful discretionary traders describe, matched to what this market's record does and doesn't show. These are conditions and track records, not instructions._

| Habit | What the record shows here | Limit of the evidence |
|---|---|---|
| **Exit line set before entry** | The split rule (taking half off early) has not beaten holding in coin-toss rounds (230 rounds). It is comfort, not edge. Paired test since Nov 4: split minus hold −1.76¢ [−4.51, +0.87], n_rounds=230 (285 reads). | On the held-back test the split can't be told apart from holding: the interval crosses 0. Comfort choices are legitimate. The record only says not to call them an edge. Source: Papers paired regrade, not yet in repo (see below). |
| **Small sizing, fixed in advance** | The default stake is 1% of the current bankroll, so a 20-window losing streak costs about a fifth of the book, not all of it. | That is arithmetic about survival, not a measured edge. No sizing rule turns a coin flip into profit. |
| **Skip bad weather** | Sits at even are coin flips (ETH 49.4% after a late sit, n=2,754). At 50¢, fee plus slippage take about 2.75¢ of each contract. | A sit-out avoids fees. It doesn't find wins. |
| **Distrust the spike** | An ETH one-minute move over 0.45% reverses first 55.2% of the time (n=270). | ETH, in % terms. That is about $270 on BTC near $60,000, **not "$10"** as the harness used to say (fixed in #155). Not exclusion-grade, since continuation runs 40.4%. |
| **A stretched move is spent** | An ETH first half ranging over 0.8% doubles its range only 3.1% of the time, but pushes 0.25% further 29.9% (n=422). | Caps the total move, not the pokes. ETH only. |
| **Name the grind, don't act on it** | An adverse grind fired on 24% of side-named finals. Those flipped 14.8% (8/54) vs 9.4% calm (16/171). | About one standard error: narration, not an effect. |
| **Journal before settlement** | The Logbook enforces it by timestamp. | No measured link between journaling and P&L exists here. Its value is honest records. |
| **Honest records** | 0 of 8,773 profit paths survived (1,946 testable, multiple-testing controlled). No forecasting arm beat the fair price across 15,918 forecasts. | A null result in this corpus, on these rules. It is not proof that no edge can ever exist. |

> These results are based on simulated or hypothetical performance results that have certain inherent limitations. Unlike the results shown in an actual performance record, these results do not represent actual trading. Also, because these trades have not actually been executed, these results may have under-or over-compensated for the impact, if any, of certain market factors, such as lack of liquidity. Simulated or hypothetical trading programs in general are also subject to the fact that they are designed with the benefit of hindsight. No representation is being made that any account will or is likely to achieve profits or losses similar to these being shown.

## Where the split figure comes from (230, 285, 971)
_Data: `core/data/record.json` item `split_rule`. **Source: Papers paired regrade, not yet in repo.** It is Papers' `ITEM2-split.md` (sha256 `2feabde3…3907`), run 2026-11-21 against main `8ef4ab13` and cited by hash in PR #107. Joseph approved the channel's "230 rounds since Nov 4" wording on 2026-11-21 at 3:09 PM MST, and this kit does not change it._

- **One study, counted two ways.** The split-rule simulation (`research/archive-grade-2026-11-19.md` §4, lines 147–155, on main) counts *observations*: a cheap side (ask ≤30¢) at one of the poster's checkpoints in a coin-toss round. The held-back test window (from Nov 4) has n=285 observations from **230 distinct rounds**. The full sample has n=971 observations from 811 rounds (686 train + 285 test; 581 + 230 rounds).
- **−2.81¢ vs −1.76¢.** −2.81¢ (the figure Joseph cited at 12:43 PM) is the split's own average over the 285 test observations. Holding averaged −1.05¢ on the same rows. Split minus hold, paired on each row, is −1.76¢. The regrade's interval resamples the 230 rounds (round-block bootstrap, B=20,000), which gives [−4.51, +0.87]: 90.3% of resamples fall below 0, but not 95%.
- **In-sample only, it trails.** Train (581 rounds): −3.29¢ [−4.95, −1.62]. Full (811 rounds): −2.84¢ [−4.29, −1.42]. Those windows were not held back.
- **What the repo has today.** The 285 and 971 rows are on main. The 230-round count and the paired figures exist only in the regrade, which `research/printed-number-census-2026-11-22.md` Finding 4 flags as unsourced in the repo. Until the regrade lands, the kit labels the figure "source: Papers paired regrade, not yet in repo." **Re-score note (2026-11-26, issue #172):** Papers' re-score overturned Finding 4 on the count — 230 is the number of distinct rounds behind the 285 test observations, so both numbers as printed here are correct and neither is a conflation of the other. The only open item is committing the `ITEM2-split.md` receipt to `research/`; it could not be found in the repo or the local workspace at the re-score batch, so the label above stands until it lands.

## Mindset notes worth writing
- The urge to chase a spike.
- Doubt at the line, where the flip grid says doubt is justified.
- The pull to trade bad weather because the last window paid, or because you're down.
- Boredom in a dead sit.
- Wanting to raise size after a loss.

A losing streak that makes you want to size up, skip the journal or stop sitting out is the mindset data doing its job. It shows the exact moment the process breaks while the money is still fake.

## Coach voice rules (for any agent speaking to a human)
- Numbers first, each with its n and basis. No urgency words, no countdown framing.
- Conditions, not commands. Describe what the record says about this kind of window. The human steers.
- No profit promises, and no implied ones ("easy", "free money"). Say plainly that the edges measured so far are near coin flips.
- "The record doesn't have that number" is a complete answer.
