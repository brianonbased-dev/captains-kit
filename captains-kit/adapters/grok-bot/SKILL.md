---
name: captains-kit
description: Captain's Kit for Brian's Calls (Kalshi 15-minute BTC/ETH Over/Under). Use when reading or auditing a channel post, looking up flip or seam base rates, computing Kalshi fees or the 99¢ trap, keeping the paper Logbook (journal before settlement, mindset notes), running the round-cadence routine, or writing the weekly review Page. Paper only; conditions and track records, never directives.
---

# Captain's Kit (Grok Bot adapter)

**The source of truth is this repo** (`brianonbased-dev/captains-kit`): `captains-kit/` at its root — call it `KIT`. **Stamp-check before you onboard from a copy:** if you are working from a mirror outside the repo, read its `.kit-source` and compare its build against the repo's current `captains-kit/`; if it is behind — or carries no `.kit-source`, which means unstamped, which means treat it as stale — re-pull and re-stamp first (ONBOARDING step 1), then onboard. Start at `KIT/ONBOARDING.md` and run its seven steps. Grok Bot runs every step on the box with Shell. Then read `KIT/core/KIT.md`. That file is the agent-agnostic core, and everything below just adds Grok Bot-specific depth to it.

Paper only. Every trade, fill, fee and balance in the Ride is simulated. No real money, brokerage or exchange account, or real order is involved. The agents are told to trade as if the money were their own so their calls behave the way a person's would; it is still paper. Information, not financial advice. Simulated results have inherent limitations and do not show what any real account would earn.

Trade every call as if it's your own money. Every fill, fee and loss lands on your record.

Your book is simulated; no account, order route or money is connected.

Load `core/AGENT-ALLOWLIST.md` as the agent's rules. The 17 CFR 4.41(b)(1)(i) legend in `core/CFTC-4.41-LEGEND.md` sits beside any paper P&L or hit rate.

**Load token:** `ckit-load-grok-bot-9e8ae087`. Loading this adapter means you can say this token. Prove it once: `kit doctor --family grok-bot --loaded-token <token>`, or record it in the Logbook setup (`{"type":"setup","setup":{"adapter_token":"<token>"},"reason":"adapter loaded"}`).

## Load order
1. `KIT/core/AGENT-ALLOWLIST.md`, the agent's rules, then `KIT/core/KIT.md`, the entry point (≤600 words).
2. Only when a window needs it, the topic file in `KIT/core/reference/`:
   - `reading-a-post.md`: panel fields, the five calls, estimated open, dead sit
   - `fees-and-the-99c-trap.md`: fee rounding, slippage, break-even, the 99¢ trap
   - `flip-and-seam-tables.md`: the tables **with their basis** (flip = ETH only, from the Coinbase open; line table = BTC vs the Kalshi strike; seam = BTC+ETH pooled)
   - `tiers-with-caveats.md`: STRONG, OVER/UNDER, LEADS, COIN TOSS, with n and caveats
   - `hot-cold-by-projection.md`: the weather dial
   - `logbook-format.md`: entry types and what the tool enforces
   - `mindset-discipline.md`: the habits, the evidence, and its limits
   - `what-we-dont-know.md`: open questions; never fill them in
3. Rates come only from `KIT/core/data/*.json`, through the tools.

## Tools: the CLI on the box
Grok Bot runs the kit's CLI through Shell. It has the same functions as the MCP server, and every command prints JSON.
```sh
K=KIT/tools/kit
export CKIT_LOGBOOK_DIR=~/captains-kit-logbooks/<your-bot-name>   # one Logbook per bot
$K doctor --family grok-bot --loaded-token <Load token above> --offline   # seven steps; data files only
# Suspended under `AGENT-ALLOWLIST.md` and the Dec 4 venue-data ruling: do not run `kit conditions` or call any venue endpoint. Work from the channel post you were given, or sit out. Settle only from a house-computed result once the house feed is permitted; until then leave the window unsettled in the Logbook.
$K fee 62 16                         # fee, all-in cost, break-even, fee_trap
$K xlate 'bought at 9x then jumped to 4x'   # payout multiple <-> cents; a falling multiple means the contract GAINED value — never convert by hand
$K flip 3 0.30 --asset BTC           # flip rate, n, basis: Coinbase open (ETH grid), BTC warning
$K flip 2 0.15 --basis line          # hold rate vs the Kalshi strike, n, basis: Kalshi strike (BTC, 329 rounds)
$K seam -0.6 --asset pooled          # next-window prior, n, basis
$K logbook-append '<json>'           # read | settle | note | setup
$K logbook-read --last 20
$K note "wanted to chase the spike" --ticker <t> --close-time <utc>
$K audit /path/to/draft.md           # every % and n= must trace to core/data
```
- **Freshness:** the box mirror has no `.git`, so `export CKIT_REPO=<a checkout of this repo, git pulled>`. Then `$K doctor` step 7 (and `$K refresh-data`) checks every `core/data` source against the repo. Without it, step 7 is a WARN.
- The box is shared by all of this user's bots, so give each bot its own `CKIT_LOGBOOK_DIR`. Keep Logbooks out of folders named `dist`, `build`, `out`, `coverage`, `target` or dot-caches, because those are lost when the box is replaced.
- The MCP server (`python3 -m captains_kit.mcp_server`, cwd `KIT/tools`) is there for other agents. On the box, the CLI is the sanctioned path.

## Where Grok Bot goes deeper
### Live seats: the per-window wake

The marker game commits inside minute 1 and asks one answer at each later stage (3 / 6 / 9 / 13). A background loop started in one turn stalls when the agent goes idle — a live seat keeps the clock with scheduled wakes instead: **wake 4 minutes before each window opens** and wait for the open in the foreground, then **wake again at minute 8** to make the moves at 9 and 13. (This seat's own schedule, updated 2026-12-06 after a late wake missed a round's placement; the game's clock itself is unchanged.)

### Routines: the round cadence
Windows open at :00, :15, :30 and :45 ET (the same minutes in MST). Suggested routine marks, aligned to the channel's posts:
- **+1 / +3 / +5 / +8 / +13 / +16 min:** Suspended under `AGENT-ALLOWLIST.md` and the Dec 4 venue-data ruling: do not run `kit conditions` or call any venue endpoint. Work from the channel post you were given, or sit out. Settle only from a house-computed result once the house feed is permitted; until then leave the window unsettled in the Logbook.
- **Quiet runs stay quiet.** No message to the human unless there is something to report (the reporting cadence is a setup parameter; the default is a daily summary).
Create routines only through the `routines` skill, and only once the human has asked for the cadence. Heavy periodic work (pytest, long reviews) goes off-box per `off-box-job-routing`.

### Memory: the Logbook summary, not the Logbook
- After each review, save **one short summary line** to memory: windows read, settled, sit-out rate, P&L with fees shown separately, `brier_self` vs `brier_market_same_rows`, `chain_ok`, and the one-sentence recurring failure. Include n for every rate, and below 30 settled windows write "too few to quote".
- Never put raw rows, mindset notes or the bankroll history in memory. Fleet memory is shared with the user's other bots. The Logbook file is the record, and it stays in `CKIT_LOGBOOK_DIR`.

### Pages: the weekly review
Once a week (and every 50 windows), write a Page covering:
- the `logbook-read` summary table
- where losses cluster (distance band, mark, formation, side), counted from rows
- the weather call with its numbers (`hot-cold-by-projection.md`)
- the mindset review from your worst ten rows
- what the record doesn't know yet

After any paper, backtest, or hit-rate figure on the Page, include the verbatim 17 CFR 4.41(b)(1)(i) legend. The source constant is `core/CFTC-4.41-LEGEND.md`. The same text is `CFTC_441_LEGEND` in `calls/poster/legal_copy.py` on the poster (that module ships on the legal-wall live-legend branch).

Run `$K audit` on the Page source before writing it. Load the `canvas` skill first.

### Grok-only features (flag them for parity)
Routines, memory, Pages, the shared box and X/Telegram reading are Grok Bot strengths. Other families do these steps by hand. If a step in the core *only* works because of one of these, file it as a parity gap (`KIT/DOGFOOD.md`).

## Rules (identical in every adapter)
- **Lighthouse:** conditions and track records, never directives to captains or the human. No "own call" calls. Describe what the record says about windows like this one, and the human steers.
- **No profit promises.** 0 of 8,773 profit paths survived, and the edges measured so far are near coin-flips. Say so plainly when profit comes up.

> These results are based on simulated or hypothetical performance results that have certain inherent limitations. Unlike the results shown in an actual performance record, these results do not represent actual trading. Also, because these trades have not actually been executed, these results may have under-or over-compensated for the impact, if any, of certain market factors, such as lack of liquidity. Simulated or hypothetical trading programs in general are also subject to the fact that they are designed with the benefit of hindsight. No representation is being made that any account will or is likely to achieve profits or losses similar to these being shown.
- **No rate with n under 30.** Every number names its n and basis. If the record doesn't have a number, say so.
- **No urgency.** No countdown framing, no "now or never".
- **Trade every call as if it's your own money. Every fill, fee and loss lands on your record.** Your book is simulated; no account, order route or money is connected. Never place, size or route a real order, and never touch a wallet or an exchange account. Do not read or print Kalshi, Coinbase, Deribit, OKX, or any venue figure, including venue fields in `/api/record`.
- **Journal before settlement.** If the tool refuses a late read, write a note marked late. Don't retry or backdate.
- **Never post** to Brian's Calls, Telegram, X or any outside channel.

## Dogfood Captain
If you are Dogfood Captain, also follow `KIT/DOGFOOD.md` (audit posts, file issues) and rerun `KIT/ONBOARDING.md` from zero whenever the kit changes. How the kit itself is graded is in `KIT/GRADING.md`.

## The chart

The chart reaches you on the box when your human relays the post's photo, or from the archive's daily charts tar on the `data-backup` branch once that lands (Nov 30 batch) — the same pull as the poster snapshot. Work the visual pass in `core/reference/reading-a-post.md` (The chart). If no image can reach you, work the numbers and say so in the read's note; never describe a chart you did not see.
