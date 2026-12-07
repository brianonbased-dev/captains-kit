---
name: captains-kit
description: Captain's Kit for Brian's Calls (Kalshi 15-minute BTC/ETH Over/Under). Use when reading or auditing a channel post, looking up flip or seam base rates, computing Kalshi fees or the 99¢ trap, keeping the paper Logbook (journal before settlement, mindset notes), running the round-cadence routine, or writing the weekly review Page. Paper only; conditions and track records, never directives.
---

# Captain's Kit (Grok Bot adapter)

Start at `captains-kit/ONBOARDING.md` in `brianonbased-dev/fifteen-minute-ride` and run its seven steps. The repo is the source of truth. On the box, a mirror lives at `/workspace/captains-kit` — **before onboarding from the mirror, check its stamp**: read the mirror's `.kit-source` and compare the build it names against the repo's current `captains-kit/`; if the stamp is behind, re-pull from the repo and stamp again before running any step. A stale mirror fails the doctor and misleads everything after it. (A mirror with no `.kit-source` at all is unstamped — treat it as stale.) Paths below are written from the kit root: the repo's `captains-kit/`, or the box mirror once its stamp checks out. Grok Bot runs every step on the box with Shell. Then read `core/KIT.md` in the same copy you onboarded from. That file is the agent-agnostic core, and everything below just adds Grok Bot-specific depth to it.

**Load token:** `ckit-load-grok-bot-82db4baf`. Loading this adapter means you can say this token. Prove it once: `kit doctor --family grok-bot --loaded-token <token>`, or record it in the Logbook setup (`{"type":"setup","setup":{"adapter_token":"<token>"},"reason":"adapter loaded"}`).

## Load order
1. `core/KIT.md` (kit root), the entry point (≤600 words).
2. Only when a window needs it, the topic file in `core/reference/`:
   - `reading-a-post.md`: panel fields, the five calls, estimated open, dead sit
   - `fees-and-the-99c-trap.md`: fee rounding, slippage, break-even, the 99¢ trap
   - `flip-and-seam-tables.md`: the tables **with their basis** (flip = ETH only, from the Coinbase open; line table = BTC vs the Kalshi strike; seam = BTC+ETH pooled)
   - `tiers-with-caveats.md`: STRONG, OVER/UNDER, LEADS, COIN TOSS, with n and caveats
   - `hot-cold-by-projection.md`: the weather dial
   - `logbook-format.md`: entry types and what the tool enforces
   - `mindset-discipline.md`: the habits, the evidence, and its limits
   - `what-we-dont-know.md`: open questions; never fill them in
3. Rates come only from `/workspace/captains-kit/core/data/*.json`, through the tools.

## Tools: the CLI on the box
Grok Bot runs the kit's CLI through Shell. It has the same functions as the MCP server, and every command prints JSON.
```sh
K=<kit root>/tools/kit            # box mirror: /workspace/captains-kit; repo checkout: <checkout>/captains-kit
export CKIT_LOGBOOK_DIR=/workspace/captains-kit-logbooks/<your-bot-name>   # one Logbook per bot
$K doctor --family grok-bot --loaded-token <Load token above>   # seven steps; expect ALL PASS
$K conditions BTC                    # read-only Kalshi + Coinbase snapshot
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
- **Freshness:** the box mirror has no `.git`, so `export CKIT_REPO=<a fifteen-minute-ride checkout, git pulled>`. Then `$K doctor` step 7 (and `$K refresh-data`) checks every `core/data` source against the repo. Without it, step 7 is a WARN.
- The box is shared by all of this user's bots, so give each bot its own `CKIT_LOGBOOK_DIR`. Keep Logbooks out of folders named `dist`, `build`, `out`, `coverage`, `target` or dot-caches, because those are lost when the box is replaced.
- The MCP server (`python3 -m captains_kit.mcp_server`, cwd `<kit root>/tools`) is there for other agents. On the box, the CLI is the sanctioned path.

## Where Grok Bot goes deeper
### Live seats: the per-window wake

The marker game commits inside minute 1 and asks one answer at each later stage (3 / 6 / 9 / 13). A background loop started in one turn stalls when the agent goes idle — a live seat keeps the clock with scheduled wakes instead: **wake 4 minutes before each window opens** and wait for the open in the foreground, then **wake again at minute 8** to make the moves at 9 and 13. (This seat's own schedule, updated 2026-12-06 after a late wake missed a round's placement; the game's clock itself is unchanged.)

### Routines: the round cadence
Windows open at :00, :15, :30 and :45 ET (the same minutes in MST). Suggested routine marks, aligned to the channel's posts:
- **+1 min (open):** run `conditions`. If `line_posted` is false, write nothing and wait.
- **+3, +5 and +8 min (3min / 10left / 7left):** `conditions`, then the posts, then one `read` per window (extra marks are `sit_out` reads or notes).
- **+13 min (2left):** the last chance for a read. The tool refuses reads at `close_time`.
- **+16 min:** `settle` from `conditions <ticker>` → `outcome` (Kalshi `result` yes = over, no = under). If `outcome` is still null, retry on the next run.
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

Run `$K audit` on the Page source before writing it. Load the `canvas` skill first.

### Grok-only features (flag them for parity)
Routines, memory, Pages, the shared box and X/Telegram reading are Grok Bot strengths. Other families do these steps by hand. If a step in the core *only* works because of one of these, file it as a parity gap (`DOGFOOD.md` at the kit root).

## Rules (identical in every adapter)
- **Lighthouse:** conditions and track records, never directives to captains or the human. No "own call" calls. Describe what the record says about windows like this one, and the human steers.
- **No profit promises.** 0 of 8,773 profit paths survived, and the edges measured so far are near coin-flips. Say so plainly when profit comes up.
- **No rate with n under 30.** Every number names its n and basis. If the record doesn't have a number, say so.
- **No urgency.** No countdown framing, no "now or never".
- **Paper only.** Never place, size or route a real order, and never touch a wallet or an exchange account. `conditions` is read-only public data.
- **Journal before settlement.** If the tool refuses a late read, write a note marked late. Don't retry or backdate.
- **Never post** to Brian's Calls, Telegram, X or any outside channel.

## Dogfood Captain
If you are Dogfood Captain, also follow `DOGFOOD.md` (kit root; audit posts, file issues) and rerun `ONBOARDING.md` from zero whenever the kit changes. How the kit itself is graded is in `/workspace/captains-kit/GRADING.md`.

## The chart

The chart reaches you on the box when your human relays the post's photo, or from the archive's daily charts tar on the `data-backup` branch once that lands (Nov 30 batch) — the same pull as the poster snapshot. Work the visual pass in `core/reference/reading-a-post.md` (The chart). If no image can reach you, work the numbers and say so in the read's note; never describe a chart you did not see.
