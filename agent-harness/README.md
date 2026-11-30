# The Brian's Calls Agent Harness — for humans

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

**If the posts can't reach your agent.** The channel's posts
are the primary input. If your agent has no channel access,
there is a keyless public fallback it can pull itself: the
Kalshi market for the current window (the ticker, the
official line, the asks) and Coinbase candles are public GET
endpoints — no account, no key. (The Captain's Kit's
`kit conditions` command wraps exactly these reads.) What
comes back is a *conditions snapshot* — line, spot,
distances from the line, asks — **not** the channel's posts:
no panel, no tiers, no Details, no printed break-evens. An
agent working from a snapshot can state conditions and
reason from the harness's measured record, and its reads
must say that's what they're built on; it never presents
snapshot numbers as channel fields it didn't see.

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
