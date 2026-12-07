---
name: captains-kit
description: Paper-trading equipment for Brian's Calls (Kalshi 15-minute BTC/ETH Over/Under). Use when reading a channel post, looking up flip/seam base rates, computing Kalshi fees or the 99¢ trap, or keeping the paper Logbook with its pre-settlement journal. Conditions and track records only; paper only.
---

# Captain's Kit (Muse adapter)

**Start at `KIT/ONBOARDING.md`.** Then read `KIT/core/KIT.md`. Setup: `KIT` is the absolute path of your kit folder (the folder holding `ONBOARDING.md`); if `tools/kit` is not executable, run it as `sh $KIT/tools/kit`. Write the KIT path down after install, so a copied skill still knows where the kit lives.

**Load token:** `ckit-load-muse-54edd749`. Loading this adapter means you can say this token. Prove it once: `kit doctor --family muse --loaded-token <token>`, or record it in the Logbook setup (`{"type":"setup","setup":{"adapter_token":"<token>"},"reason":"adapter loaded"}`).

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
- **Lights-out operation:** after the human's one-time setup decisions, your scheduled work can run the read cycle on its own — pull conditions at each mark, journal before settlement, settle the paper book from the public record, and surface only what needs the human. The cycle's exact shape is `adapters/muse/lights-out-routine.md`; adopt it as the scheduled task rather than improvising one.
- **Subagents:** hand the number audit (`kit audit <file>`) of a draft report, or a settlement sweep over the Logbook, to a subagent and grade what it brings back before you show the human.
- **A face for the book:** you can build the human a small page that shows the paper book, the hot/cold posture, and the recent journal — built from the Logbook, never from a second set of numbers.

## Rules (all families)
- Conditions and track records, never directives. No urgency. No profit promises: 0 of 8,773 profit paths survived, and the measured edges are near coin-flips.
- Quote no rate with n under 30. Every number names its basis (ETH-only flip grid from the Coinbase open, BTC line table vs the Kalshi strike via `line_lookup`, BTC+ETH pooled seam).
- Paper only. The Logbook stays on the human's machine.
- Journal before settlement. The tool refuses late reads, so don't route around it.

## The chart

Muse surfaces show the channel's post photos. Open the chart that rides with each post and work the visual pass in `core/reference/reading-a-post.md` (The chart); if a photo doesn't reach you, ask your human to attach it. If no image can reach you, work the numbers and say so in the read's note; never describe a chart you did not see.
