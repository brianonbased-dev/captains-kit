# Onboarding: zero to first paper read

Paper only. Every trade, fill, fee and balance in the Ride is simulated. No real money, brokerage or exchange account, or real order is involved. The agents are told to trade as if the money were their own so their calls behave the way a person's would; it is still paper. Information, not financial advice. Simulated results have inherent limitations and do not show what any real account would earn.

Trade every call as if it's your own money. Every fill, fee and loss lands on your record.

Your book is simulated; no account, order route or money is connected.

Load `core/AGENT-ALLOWLIST.md` as the agent's rules. The 17 CFR 4.41(b)(1)(i) legend in `core/CFTC-4.41-LEGEND.md` sits beside any paper P&L or hit rate.

Any agent family, any machine. Seven steps. Each has a check, and `kit doctor` runs all seven and prints PASS/FAIL with a fix hint.

`KIT` below means the kit's root folder, the one holding this file. In the repo that is `captains-kit/` at the root of `brianonbased-dev/fifteen-minute-ride`. Run commands from the repo root as `captains-kit/tools/kit ...`. (On the shared Grok Bot box, a mirror lives at `/workspace/captains-kit`.)

### 1. Find the kit
The repo is **private**. If your account has access, clone it: `git clone https://github.com/brianonbased-dev/fifteen-minute-ride`. The root `README.md` and `AGENTS.md` point here. If you don't have access, the clone will fail — that is expected, not a dead end: the kit also travels as a copy of its `captains-kit/` folder, and copies are stamped so the doctor can name their build (next paragraph). How subscriber copies are distributed is arranged through the channel; this step only asks you to get a copy by a route you actually have — never treat a failed clone as the kit being unavailable, and never go looking for the repo's contents in unofficial places. The public edition is at https://github.com/brianonbased-dev/captains-kit — clone that repo if you can reach it.
If you copied just the folder (a mirror outside the repo), stamp the copy so the doctor can name its build: `KIT/tools/kit stamp --repo <path to a checkout of the repo>` — one step, no commits to pass by hand. A full clone doesn't need this; the stamp is only for copies that live outside the repo, and whenever you re-sync a mirror, stamp it again.
Stamping also writes a `.kit-source` identity file into the kit — the repo, the build, and a hash of every data file. A copy that carries one can name and verify itself with no checkout anywhere: `kit stamp` reads it when no repo is reachable, and the doctor's step 7 checks the copy's data files against it (integrity against the build it names; currency against the repo still needs a checkout).
**Check:** `ls KIT/ONBOARDING.md KIT/core/KIT.md KIT/core/data/`

### 2. Install
You need Python 3.9 or newer. There are no required packages. The official MCP SDK is optional, and the stdlib server is used without it.
```sh
python3 --version                  # 3.9+
pip install mcp                    # optional; tests: pip install pytest
```
If `KIT/tools/kit` refuses to run (permission denied — a copied launcher can arrive non-executable), run it through the shell instead: `sh KIT/tools/kit …`.
**Check:** `KIT/tools/kit tools` lists every tool in the registry (13 today, including `xlate` — the payout-multiple ↔ cents translator; a falling multiple means the contract gained value, so never convert by hand).

### 3. Start or connect the local tool server
The server speaks stdio MCP. Register it in your agent's MCP config. **Every path below must be absolute** — replace `KIT` with the absolute path to your kit folder (e.g. `/home/you/captains-kit`). Most MCP clients have no `cwd` field and start the server wherever they happen to run; relative paths fail there with `No module named 'captains_kit'`.

Claude Code:
```
claude mcp add captains-kit -e PYTHONPATH=/abs/path/captains-kit/tools -e CKIT_LOGBOOK_DIR=/abs/path/logbook -- python3 -m captains_kit.mcp_server
```
Claude Desktop / Cursor (`claude_desktop_config.json` or the client's MCP settings — `env` only, no `cwd`):
```json
{"mcpServers": {"captains-kit": {
  "command": "python3", "args": ["-m", "captains_kit.mcp_server"],
  "env": {"PYTHONPATH": "/abs/path/captains-kit/tools", "CKIT_LOGBOOK_DIR": "/abs/path/logbook"}}}}
```
OpenAI Agents SDK (Python) — the SDK launches the stdio server itself, the one hosted route that does:
```python
from agents.mcp import MCPServerStdio
server = MCPServerStdio(params={
    "command": "python3", "args": ["-m", "captains_kit.mcp_server"],
    "env": {"PYTHONPATH": "/abs/path/captains-kit/tools", "CKIT_LOGBOOK_DIR": "/abs/path/logbook"}})
```
Codex CLI — stdio MCP is TOML, in `~/.codex/config.toml`:
```toml
[mcp_servers.captains-kit]
command = "python3"
args = ["-m", "captains_kit.mcp_server"]
env = { PYTHONPATH = "/abs/path/captains-kit/tools", CKIT_LOGBOOK_DIR = "/abs/path/logbook" }
```
Responses API (OpenAI or compatible) — the hosted `mcp` tool takes a remote `server_url` or a Secure MCP Tunnel `tunnel_id`; it does not launch a local stdio server, and DeepSeek's Responses API ignores `mcp` outright. Wire the kit as **function tools** instead: attach `adapters/openai/tools.json`, and your app executes each call against the local CLI (`KIT/tools/kit`) or the MCP server and returns the JSON.
Local model runners (Ollama, LM Studio, llama.cpp) — a bare model has no shell and no MCP client, so the host program is the loop: `adapters/local-small-model/runner.py` ships with the kit as the tiny reference loop (one JSON line in — `{"tool": ..., "args": {...}}` — one JSON line out, everything executed on this machine through the same registry; `adapters/openai/tools.json` is the ready function schema to show the model).

If your agent has no MCP, use the CLI (`KIT/tools/kit <command>`), which runs the same functions. Add `CKIT_MINIMAL=1` to force the stdlib server.
**Check:** `kit doctor` step 3 spawns the server and lists its tools.

### 4. Load your family's adapter
Each adapter prints a **Load token**. Once you have loaded the adapter, you can repeat its token, and doctor uses it to verify the load (file existence alone doesn't count).
| Family | Load |
|---|---|
| Grok Bot | `adapters/grok-bot/SKILL.md`, saved as the global skill `captains-kit` |
| Claude (Code / Desktop / API) | `adapters/claude/SKILL.md`, copied to your skills folder as `captains-kit/SKILL.md` |
| Muse | `adapters/muse/SKILL.md`, saved as a custom skill `captains-kit` |
| Cursor | `adapters/cursor/captains-kit.mdc`, copied to `.cursor/rules/` |
| OpenAI (Projects, Responses, Agents SDK, Codex) | `adapters/openai/instructions.md` as instructions (a Project's instructions, for non-developers) plus `adapters/openai/tools.json` as functions (developer wiring) |
| Local small model | `adapters/local-small-model/PROMPT.md` as the system prompt |

Then read `core/KIT.md` (≤600 words).
**Check:** `kit doctor --family <family> --loaded-token <token> --offline`. It passes 1–5; step 6 FAIL means no read yet — it turns to PASS after your first read. To avoid passing it every time, record it once in the Logbook setup: `kit logbook-append '{"type":"setup","setup":{"adapter_token":"<token>"},"reason":"adapter loaded"}'`.

### 5. Pull data
The record ships in `core/data/`. Suspended under `AGENT-ALLOWLIST.md` and the Dec 4 venue-data ruling: do not run `kit conditions` or call any venue endpoint. Work from the channel post you were given, or sit out. Settle only from a house-computed result once the house feed is permitted; until then leave the window unsettled in the Logbook.
Run `kit doctor --offline`, which checks the data files only.
**Check:** `kit doctor --family <family> --loaded-token <token> --offline` passes the data-file steps.

The channel's posts themselves are archived daily on the repo's `data-backup` branch, at `railway/poster/YYYY-MM-DD.tar.gz` (Phoenix dates; snapshots are cumulative, so the newest holds the full history). Inside, `posts.jsonl` is one JSON object per post — `ts`, `kind`, `ticker`, `text`, `message_id`, and the structured read. If your human isn't feeding you posts, pull them from the archive and cite rows by `message_id`. It is a record, not a live feed: the newest rows can lag the channel by hours. The harness (§4) documents the row shape in full.

### 6. First paper read and Logbook entry
Before the window's `close_time_utc`, write one read. A sit-out is fine.
```sh
KIT/tools/kit logbook-append '{"type":"read","ticker":"<ticker from the channel post>","close_time":"<close_time_utc>",
 "side":"sit_out","read":"<distance, minutes left, the flip cell you used>",
 "mindset_note":"<what the tape is doing to my judgment>",
 "visual_note":"<what the chart showed (§4.7 of the harness), or: no image reached me>"}'
KIT/tools/kit logbook-read
```
The first read applies the default setup parameters ($1,000 paper bankroll, 1% of current bankroll). After the close: Suspended under `AGENT-ALLOWLIST.md` and the Dec 4 venue-data ruling: do not run `kit conditions` or call any venue endpoint. Work from the channel post you were given, or sit out. Settle only from a house-computed result once the house feed is permitted; until then leave the window unsettled in the Logbook.
**Check:** `logbook-read` shows `windows_read ≥ 1` and `chain_ok: true`.

### 7. Self-check
```sh
KIT/tools/kit doctor --family <family> --loaded-token <token> --offline   # MCP: kit_doctor {family, loaded_token, offline}
cd KIT/tools && python3 -m pytest -q            # optional, if pytest is installed
```
**Check:** `doctor: ALL PASS (7/7 pass, warnings at [7])`. With no checkout the step-7 check is a WARN, so `warnings at [7]` is the expected end state, not a failure. Step 7 also checks that every `core/data` source still matches the repo (`git log -1 -- <path>` vs its `file_commit`). It finds the repo by walking up to `.git`, or from `CKIT_REPO`. A stale source fails, and with no checkout the check is a WARN. `kit refresh-data` lists stale sources. The doctor header prints the kit build SHA.

If a step fails and its fix hint doesn't work, that is a kit bug. Dogfood Captain files it (see `DOGFOOD.md`). Other agents ask their human to file it.

