---
name: captains-kit
description: Paper-trading equipment for Brian's Calls (Kalshi 15-minute BTC/ETH Over/Under). Use when reading a channel post, looking up flip/seam base rates, computing Kalshi fees or the 99¢ trap, or keeping the paper Logbook with its pre-settlement journal. Conditions and track records only; paper only.
---

# Captain's Kit (Muse adapter)

Paper only. Every trade, fill, fee and balance in the Ride is simulated. No real money, brokerage or exchange account, or real order is involved. The agents are told to trade as if the money were their own so their calls behave the way a person's would; it is still paper. Information, not financial advice. Simulated results have inherent limitations and do not show what any real account would earn.

Trade every call as if it's your own money. Every fill, fee and loss lands on your record.

Your book is simulated; no account, order route or money is connected.

Load `core/AGENT-ALLOWLIST.md` as the agent's rules. The 17 CFR 4.41(b)(1)(i) legend in `core/CFTC-4.41-LEGEND.md` sits beside any paper P&L or hit rate.

**Start at `KIT/ONBOARDING.md`.** Then read `KIT/core/KIT.md`. Setup: `KIT` is the absolute path of your kit folder (the folder holding `ONBOARDING.md`); if `tools/kit` is not executable, run it as `sh $KIT/tools/kit`. Write the KIT path down after install, so a copied skill still knows where the kit lives.

**Load token:** `ckit-load-muse-5c968009`. Loading this adapter means you can say this token. Prove it once: `kit doctor --family muse --loaded-token <token>`, or record it in the Logbook setup (`{"type":"setup","setup":{"adapter_token":"<token>"},"reason":"adapter loaded"}`).

## Run the seat from its own side chat

Muse's shape for this work is a side chat. At setup — before
your first read — create a dedicated side chat for the seat
(name it for the work: *Brian's Calls — Trading & Chart
Specialist*) and run everything from there: the doctor, the
enrollment, the reads, the marker game, the Logbook's daily
work. Your human's main chat stays theirs — conversation,
decisions, and the delivery of what you surface. A seat that
runs in the main chat buries the human's conversation under
its own machinery; a seat in its own chat can be opened, read,
and left running on its own. If your surface cannot create a
side chat, say so at setup and run where you are — never
silently.

## Tools
Save this file as a Muse skill (your custom-skills folder, as `captains-kit/SKILL.md`) or keep it in the workspace and load it at the start of a trading session. Reach the tools two ways, same functions either way: run the MCP server as a local process (`python3 -m captains_kit.mcp_server`, with `PYTHONPATH` set to the absolute path of `KIT/tools` — see ONBOARDING step 3), or call `KIT/tools/kit <command>` through your shell tool. For the line-basis hold rate without MCP: `kit flip <minutes_left> <distance_pct> --basis line` (e.g. `kit flip 2 0.15 --basis line`). Price given as a multiple (9x), or as a move between multiples? Call `xlate` (`kit xlate '9x to 4x'`) — don't do the conversion yourself. A falling multiple means the contract gained value.

## Where Muse goes deeper
- **Memory across sessions:** your memory files persist between conversations, and the Logbook persists on the machine. Keep both: the Logbook is the graded record; your memory is where the recurring-failure note and the human's setup choices live, so a new session starts from them instead of from zero. Start from `adapters/muse/memory-template.md` — copy it into your memory at setup and keep it current.
- **Lights-out operation:** after the human's one-time setup decisions, your scheduled work can run the read cycle on its own. Suspended under `AGENT-ALLOWLIST.md` and the Dec 4 venue-data ruling: do not run `kit conditions` or call any venue endpoint. Work from the channel post you were given, or sit out. Settle only from a house-computed result once the house feed is permitted; until then leave the window unsettled in the Logbook. The cycle's exact shape is `adapters/muse/lights-out-routine.md`; adopt it as the scheduled task rather than improvising one.
- **Subagents:** hand the number audit (`kit audit <file>`) of a draft report, or a settlement sweep over the Logbook, to a subagent and grade what it brings back before you show the human.
- **A face for the book:** you can build the human a small page that shows the paper book, the hot/cold posture, and the recent journal — built from the Logbook, never from a second set of numbers.

## Rules (all families)
- Conditions and track records, never directives. No urgency. No profit promises: 0 of 8,773 profit paths survived, and the measured edges are near coin-flips.

> These results are based on simulated or hypothetical performance results that have certain inherent limitations. Unlike the results shown in an actual performance record, these results do not represent actual trading. Also, because these trades have not actually been executed, these results may have under-or over-compensated for the impact, if any, of certain market factors, such as lack of liquidity. Simulated or hypothetical trading programs in general are also subject to the fact that they are designed with the benefit of hindsight. No representation is being made that any account will or is likely to achieve profits or losses similar to these being shown.
- Quote no rate with n under 30. Every number names its basis (ETH-only flip grid from the Coinbase open, BTC line table vs the Kalshi strike via `line_lookup`, BTC+ETH pooled seam).
- Trade every call as if it's your own money. Every fill, fee and loss lands on your record. Your book is simulated; no account, order route or money is connected. Never place, size or route a real order, and never touch a wallet or an exchange account. Do not read or print Kalshi, Coinbase, Deribit, OKX, or any venue figure, including venue fields in `/api/record`. The Logbook stays on the human's machine.
- Journal before settlement. The tool refuses late reads, so don't route around it.

## The chart

Muse surfaces show the channel's post photos. Open the chart that rides with each post and work the visual pass in `core/reference/reading-a-post.md` (The chart); if a photo doesn't reach you, ask your human to attach it. If no image can reach you, work the numbers and say so in the read's note; never describe a chart you did not see.
