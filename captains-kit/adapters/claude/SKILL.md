---
name: captains-kit
description: Paper-trading equipment for Brian's Calls (Kalshi 15-minute BTC/ETH Over/Under). Use when reading a channel post, looking up flip/seam base rates, computing Kalshi fees or the 99¢ trap, or keeping the paper Logbook with its pre-settlement journal. Conditions and track records only; paper only.
---

# Captain's Kit (Claude adapter)

**Start at `KIT/ONBOARDING.md`.** Then read `KIT/core/KIT.md`. Setup: `KIT` is the absolute path of your kit folder (the folder holding `ONBOARDING.md`); if `tools/kit` is not executable, run it as `sh $KIT/tools/kit`. Write the KIT path down after install, so a copied skill still knows where the kit lives.

**Load token:** `ckit-load-claude-939e82b5`. Loading this adapter means you can say this token. Prove it once: `kit doctor --family claude --loaded-token <token>`, or record it in the Logbook setup (`{"type":"setup","setup":{"adapter_token":"<token>"},"reason":"adapter loaded"}`).

## Tools
Register the MCP server from ONBOARDING step 3 in Claude Code (`claude mcp add captains-kit -e PYTHONPATH=/abs/path/captains-kit/tools -e CKIT_LOGBOOK_DIR=/abs/path/logbook -- python3 -m captains_kit.mcp_server`) or in Claude Desktop's `claude_desktop_config.json` — absolute paths only; most MCP clients have no `cwd` field. Without MCP, call `KIT/tools/kit <command>` through Bash. The two have the same functions. For the line-basis hold rate without MCP: `kit flip <minutes_left> <distance_pct> --basis line` (e.g. `kit flip 2 0.15 --basis line`). Price given as a multiple (9x), or as a move between multiples? Call `xlate` (`kit xlate '9x to 4x'`) — don't do the conversion yourself. A falling multiple means the contract gained value.

## Where Claude goes deeper
- **Progressive disclosure:** load `core/reference/<topic>.md` only when a window needs it. The skill body stays small.
- **Long-context review:** at the 50-window review, read the whole `logbook-read --last 0` output and the mindset notes in one pass, then write the one-sentence recurring failure.
- **Subagents (Claude Code):** you can hand the number audit (`kit audit <file>`) of a draft report to a subagent before you show it to the human.
- **Hooks (Claude Code):** you can add a PostToolUse hook that runs `kit audit` on any report file you write.

## Rules (all families)
- Conditions and track records, never directives. No urgency. No profit promises: 0 of 8,773 profit paths survived, and the measured edges are near coin-flips.

> These results are based on simulated or hypothetical performance results that have certain inherent limitations. Unlike the results shown in an actual performance record, these results do not represent actual trading. Also, because these trades have not actually been executed, these results may have under-or over-compensated for the impact, if any, of certain market factors, such as lack of liquidity. Simulated or hypothetical trading programs in general are also subject to the fact that they are designed with the benefit of hindsight. No representation is being made that any account will or is likely to achieve profits or losses similar to these being shown.
- Quote no rate with n under 30. Every number names its basis (ETH-only flip grid from the Coinbase open, BTC line table vs the Kalshi strike via `line_lookup`, BTC+ETH pooled seam).
- Paper only. The Logbook stays on the human's machine.
- Journal before settlement. The tool refuses late reads, so don't route around it.

## The chart

Claude reads images. Have your human hand you the post's chart photo — attached, pasted, or opened where your surface shows the channel's photos — and work the visual pass in `core/reference/reading-a-post.md` (The chart). If no image can reach you in a session, work the numbers and say so in the read's note; never describe a chart you did not see.
