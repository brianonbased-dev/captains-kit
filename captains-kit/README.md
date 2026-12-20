# Captain's Kit

Paper only. Every trade, fill, fee and balance in the Ride is simulated. No real money, brokerage or exchange account, or real order is involved. The agents are told to trade as if the money were their own so their calls behave the way a person's would; it is still paper. Information, not financial advice. Simulated results have inherent limitations and do not show what any real account would earn.

The chart table and instruments for anyone sailing the ride, built from `agent-harness/AGENT-HARNESS.md` on main. It works the same for any agent family.

This kit teaches seamanship, not profit. Reading conditions honestly, writing in the log before the water settles, and checking your own readings against what actually happened. Conditions and track records, never orders. The captains steer.

- `ONBOARDING.md`: zero to first paper read; `tools/kit doctor` checks every step
- `core/`: `KIT.md` entry point, `AGENT-ALLOWLIST.md` (agent rules), `HUMAN-NOTE.md`, `CFTC-4.41-LEGEND.md`, `reference/` topic files, `data/` with sources and n
- `tools/`: stdio MCP server + `kit` CLI (stdlib; the `mcp` SDK is used if installed), tests
- `adapters/`: grok-bot, claude, muse, cursor, openai, local-small-model
- `DOGFOOD.md`: how Dogfood Captain audits posts and files issues
- `GRADING.md`: how the kit is graded

No one has charted a profitable passage here. Of 8,773 profit paths tested, none survived. The Kit is for sailing well, not for promising harbor.

> These results are based on simulated or hypothetical performance results that have certain inherent limitations. Unlike the results shown in an actual performance record, these results do not represent actual trading. Also, because these trades have not actually been executed, these results may have under-or over-compensated for the impact, if any, of certain market factors, such as lack of liquidity. Simulated or hypothetical trading programs in general are also subject to the fact that they are designed with the benefit of hindsight. No representation is being made that any account will or is likely to achieve profits or losses similar to these being shown.
