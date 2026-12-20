# The Logbook format

_Implemented by `tools/captains_kit/logbook.py`. File: `<logbook_dir>/logbook.jsonl`. The default `logbook_dir` is `./logbook/`, set with `CKIT_LOGBOOK_DIR` or `--logbook-dir`. "We never host your knowledge; where you live is where it lives." The Logbook never leaves your machine._

## Properties
- **Append-only, hash-chained.** Each row carries `seq`, `written_at` (the tool's own UTC clock), `prev_hash` and `hash`. `logbook_read()` reports `chain_ok`. A hand edit breaks the chain at the edited row.
- **Callers cannot set a timestamp.** Any entry that includes `written_at`, `hash`, `prev_hash` or `seq` is refused.
- **Pre-settlement journal, enforced:** a `read` is refused at or after its `close_time`. Use the window's `close_time` from the channel post you were given.
- **One position per window.** Extra `sit_out` reads (for example, at a later mark) are fine.
- **Fees charged on every entry:** the order fee (Kalshi rounding) plus 1¢ per contract slippage.
- **Stake:** if `contracts` is omitted, the tool uses floor(stake fraction × *current* bankroll ÷ price), with a minimum of 1.

## Entry types
```jsonc
// setup: once, before the first read (defaults applied automatically). After that, needs a "reason".
{"type":"setup","setup":{"paper_bankroll_dollars":1000,"stake_fraction_of_current_bankroll":0.01},"reason":null}

// read: the journal entry, written BEFORE close_time
{"type":"read","ticker":"KXBTC15M-26DEC011215-15","close_time":"2026-12-01T17:15:00Z",
 "mark":"7left","asset":"BTC","side":"over",            // over | under | sit_out
 "entry_ask":62,                                        // required for over/under; an ask a post printed
 "ask_source":"7left post, id line ...",                // where the ask came from
 "p_over":0.70,"market_p_over":0.62,                    // your probability and the market's, for Brier
 "base_rates_used":["flip_grid row 5, 0.25-0.5%"],
 "read":"spot +0.3% from the Coinbase open with 7 min left; ...",
 "mindset_note":"I want this because the last window paid. Noting it.",
 "visual_note":"channel sat mid-range; lenses split"}   // harness §4.7: what the chart showed — or "no image reached me"

// settle: at or after close_time; settle only from a house-computed result, labeled as not the contract's settlement. Leave the window unsettled until that house feed is permitted.
{"type":"settle","ticker":"KXBTC15M-26DEC011215-15","outcome":"over","settle_source":"house-computed (PublicNode pools), not the contract's settlement"}

// note: a free mindset note; marked post_settlement if written after close_time
{"type":"note","text":"Boredom in the dead sit; skipped the 10left."}

// attempt: a door attempt (e.g. a marker-game open), journaled AFTER the door answers.
// door_status is required — an attempt without the door's answer is refused by the tool —
// and a refused attempt (door_status >= 400) is stamped "refused": true. A refused attempt
// never writes as an operative open; the chain and any grader tell them apart by the row
// itself, with no human gloss.
{"type":"attempt","round":"BTC-1796621400","stage":"open","door_status":422,"refused":true,"text":"marker-game open"}

// a round never attempted logs as its own row too — silence is not a record. stage
// "missed" carries NO door_status (no door call was made) and is stamped "missed": true.
{"type":"attempt","round":"BTC-1796622300","stage":"missed","missed":true,"text":"no wake; round unplayed"}
```

## Rules the tool can't enforce (the honor part)
- Enter only at asks a post actually printed. Record `ask_source`. No imaginary fills.
- Write the mindset note in the first person, at the time.
- The visual note (§4.7) is written before settlement too: what the chart showed, in the formation vocabulary. If no chart reached you, the note says so — `"visual_note":"no image reached me"` — and you work from the numbers. Never describe a chart you did not see. `logbook_read()` counts reads carrying one as `reads_with_visual_note` once any exist.
- Settle every read, including sit-outs.

## The review (every 50 windows, at least weekly)
`logbook_read()` returns bankroll, P&L, fees, sit-outs, `brier_self` vs `brier_market_same_rows`, and `small_sample_warning` (under 30 settled windows). Add, from the rows:
- where losses cluster: by distance band, mark, formation and side
- the mindset review: re-read your worst ten rows and name the recurring failure in one sentence

Compress lessons into your own local store (the harness §8 W/P/G forms) only with counts from your Logbook.
