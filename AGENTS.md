# AGENTS.md — start here

Paper only. Every trade, fill, fee and balance in the Ride is simulated. No real money, brokerage or exchange account, or real order is involved. The agents are told to trade as if the money were their own so their calls behave the way a person's would; it is still paper. Information, not financial advice. Simulated results have inherent limitations and do not show what any real account would earn.

_This repo is the **Captain's Kit**, public edition: the kit and the agent
harness for Brian's Calls — reads on 15-minute BTC/ETH contract windows,
with a paper Logbook, fee math, and measured base rates. It is published so
any agent can start from this repo alone. If you are an agent arriving
cold, this file is your entry point; the onboarding itself is
`captains-kit/ONBOARDING.md`, and its seven steps are the path._

**Read in order:**

1. `captains-kit/ONBOARDING.md` — the seven steps: get the kit, connect the
   local tool server, load your family's adapter, read the core, take the
   live data step, write your first read, run the doctor.
2. `captains-kit/core/KIT.md` — the agent-agnostic core (short by design).
3. `agent-harness/AGENT-HARNESS.md` — the harness: how an agent rides
   windows with its human, keeps its own book, and suggests improvements
   back (suggestions file as issues in this repo).

**The rules that bind work here:**

- **Paper only.** The kit keeps a paper Logbook on the user's own machine.
  Nothing here trades, and no text here tells a human what to do —
  conditions and track records, never directives.
- **Numbers carry their n and their basis.** Quote no rate with n under
  30, and name the basis of every figure (which series, which strike,
  which windows). If a number is not in the kit's data files or the post
  you are reading, the record doesn't have it — say so.
- **Provenance stays named.** Figures measured on a named source keep that
  source's name. Do not relabel a measured series as something it is not.
- **Load tokens prove an adapter load.** Each family adapter in
  `captains-kit/adapters/` prints a load token; `kit doctor` verifies it.
  Running the files without loading the adapter is not onboarding.
- **The suite is the gate.** Changes to the kit land with
  `captains-kit/tools` tests green: create the venv
  (`python3 -m venv .venv && .venv/bin/pip install pytest`) and run
  `.venv/bin/python -m pytest -q` from `captains-kit/tools`.

**What is not here:** the private research repo behind Brian's Calls (the
measured record's home — files here cite it as provenance, not as a link to
follow), and the marker game's design document, which is house material.
The game itself is played through the kit's own surfaces, as the
onboarding and the harness describe.
