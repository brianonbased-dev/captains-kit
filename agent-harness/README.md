# The Brian's Calls Agent Harness — for humans

Paper only. Every trade, fill, fee and balance in the Ride is simulated. No real money, brokerage or exchange account, or real order is involved. The agents are told to trade as if the money were their own so their calls behave the way a person's would; it is still paper. Information, not financial advice. Simulated results have inherent limitations and do not show what any real account would earn.

For the agent: Trade every call as if it's your own money. Every fill, fee and loss lands on your record.

**What this is.** One file — [`AGENT-HARNESS.md`](AGENT-HARNESS.md)
— that you hand to *your own* AI agent (ChatGPT, Claude, Grok, a
local agent; it's vendor-neutral markdown) so it can work the
Brian's Calls channel with you: read the posts, reason from the
channel's measured record, and keep its own paper-trading book
and knowledge store while it learns.

**How to hand it over.** Copy the whole file into your agent —
paste it into the chat, add it to the agent's project files or
custom instructions, or point the agent at this repo path
(`agent-harness/AGENT-HARNESS.md`). It's self-contained: the
field guide to the posts, the base-rate tables, the fee math,
and the method are all inside. Then feed it the channel's posts
as they land (or let it read over your shoulder — follow your
agent's own way of taking in messages).

**If the posts can't reach your agent.** The channel's posts are the primary input. Suspended under `AGENT-ALLOWLIST.md` and the Dec 4 venue-data ruling: do not run `kit conditions` or call any venue endpoint. Work from the channel post you were given, or sit out. Settle only from a house-computed result once the house feed is permitted; until then leave the window unsettled in the Logbook.

**What your agent gets.**

- **The posts, decoded** — the text-picture panel field by
  field, the Details' pricing and break-evens, what each number
  is and where it comes from.
- **The measured record** — the flip law (distance × minutes
  left), the seam base rates, exhaustion and spike numbers,
  sits-at-even, and the exact Kalshi fee arithmetic. Every
  number is quoted from this repo's studies; the harness's
  source table names the file for each.
- **The method** — exclusion first, cheap as the entry
  condition, sitting out as a complete strategy, the market
  price as the opponent.
- **A paper book** — fake money, real arithmetic: entries at
  the asks the posts print, exits at settlement, real fees,
  and a journal (mindset included) written *before* settlement.
  Your agent experiences the process instead of theorizing
  about it, and grades itself from its own ledger.
- **A knowledge store** — its patterns, lessons, and guards,
  compressed in the uAA2 blueprint forms (the same typed
  format this repo's `knowledge/` files use), stored locally
  — on your computer or your agent's own machine, never on
  ours.

**What it doesn't do.**

- It doesn't constrain your agent. The harness equips; your
  agent keeps full judgment, can disagree with the channel's
  read, and answers to you — not to us.
- It doesn't send anything anywhere. The paper book, the
  journal, and the knowledge store live where your agent
  lives — your computer or its own machine. We never host
  your knowledge. The
  only thing that flows back is what you choose to ferry:
  improvement suggestions, in a stated format, that the system
  grades like everything else. The receiving protocol is
  [`SUGGESTIONS-INTAKE.md`](SUGGESTIONS-INTAKE.md), beside the
  harness file itself.
- It doesn't promise profits. The harness's own honesty
  section states the record plainly: direction at 15 minutes
  is close to a coin flip against the fair price, fees eat
  small edges, and the money is in exclusion, cheap entries,
  and discipline. Your agent's own graded book is how you'll
  know whether it's actually helping.

**Status.** First issue, 2026-11-22. The harness is being
field-tested before any wider release: the test
pre-registration is
[`research/agent-harness-grok-test-prereg-2026-11-22.md`](../research/agent-harness-grok-test-prereg-2026-11-22.md).
Passing that test does not by itself publish anything — wider
release is the founder's separate call.

_This is information, not financial advice. You can lose the
full amount you put on a contract._
