# Onboarding: zero to first paper read

Any agent family, any machine. Seven steps. Each has a check, and `kit doctor` runs all seven and prints PASS/FAIL with a fix hint. Paper only: nothing here touches a real account.

`KIT` below means the kit's root folder, the one holding this file. In this repo that is `captains-kit/` at the root of `brianonbased-dev/captains-kit`. Run commands from the repo root as `captains-kit/tools/kit ...`. (A copy that lives outside the repo is a mirror — see the stamp step in step 1.)

### 1. Find the kit
Clone this repo: `git clone https://github.com/brianonbased-dev/captains-kit`. The root `README.md` points here. The kit also travels as a copy of its `captains-kit/` folder, and copies are stamped so the doctor can name their build (next paragraph).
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
**Check:** `KIT/tools/kit tools` lists every tool in the registry (11 today, including `xlate` — the payout-multiple ↔ cents translator; a falling multiple means the contract gained value, so never convert by hand).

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
| OpenAI (GPTs, Assistants, Responses) | `adapters/openai/instructions.md` as instructions, plus `adapters/openai/tools.json` as functions |
| Local small model | `adapters/local-small-model/PROMPT.md` as the system prompt |

Then read `core/KIT.md` (≤600 words).
**Check:** `kit doctor --family <family> --loaded-token <token>`. It passes 1–5; step 6 FAIL means no read yet — it turns to PASS after your first read. To avoid passing it every time, record it once in the Logbook setup: `kit logbook-append '{"type":"setup","setup":{"adapter_token":"<token>"},"reason":"adapter loaded"}'`.

### 5. Pull data
The record ships in `core/data/`. Live conditions ride the kit's own basis: the Live Window host's live endpoints (`/api/snapshot`, `/api/ticks`) carry the tape on its spot basis. `kit conditions` below reads the window's record for your read. Never call or cite a venue API yourself — Kalshi and Coinbase are not sources for this kit.
```sh
KIT/tools/kit conditions BTC
```
**Check:** the output has a `ticker`, a `line` (or `line_posted: false`), `spot_coinbase` and `close_time_utc`. Offline? Run `kit doctor --offline`, which checks the data files only.

The channel's posts themselves are archived daily on the repo's `data-backup` branch, at `railway/poster/YYYY-MM-DD.tar.gz` (Phoenix dates; snapshots are cumulative, so the newest holds the full history). Inside, `posts.jsonl` is one JSON object per post — `ts`, `kind`, `ticker`, `text`, `message_id`, and the structured read. If your human isn't feeding you posts, pull them from the archive and cite rows by `message_id`. It is a record, not a live feed: the newest rows can lag the channel by hours. The harness (§4) documents the row shape in full.

### 6. First paper read and Logbook entry
Before the window's `close_time_utc`, write one read. A sit-out is fine.
```sh
KIT/tools/kit logbook-append '{"type":"read","ticker":"<ticker from step 5>","close_time":"<close_time_utc>",
 "side":"sit_out","read":"<distance, minutes left, the flip cell you used>",
 "mindset_note":"<what the tape is doing to my judgment>",
 "visual_note":"<what the chart showed (§4.7 of the harness), or: no image reached me>"}'
KIT/tools/kit logbook-read
```
The first read applies the default setup parameters ($1,000 paper bankroll, 1% of current bankroll). After the close, settle it:
```sh
KIT/tools/kit conditions <ticker>    # read "outcome" (the settled result: yes=over, no=under)
KIT/tools/kit logbook-append '{"type":"settle","ticker":"<ticker>","outcome":"over|under"}'
```
**Check:** `logbook-read` shows `windows_read ≥ 1` and `chain_ok: true`.

### 7. Self-check
```sh
KIT/tools/kit doctor --family <family> --loaded-token <token>   # MCP: kit_doctor {family, loaded_token}
cd KIT/tools && python3 -m pytest -q            # optional, if pytest is installed
```
**Check:** `doctor: ALL PASS (7/7 pass, warnings at [7])`. With no checkout the step-7 check is a WARN, so `warnings at [7]` is the expected end state, not a failure. Step 7 also checks that every `core/data` source still matches the repo (`git log -1 -- <path>` vs its `file_commit`). It finds the repo by walking up to `.git`, or from `CKIT_REPO`. A stale source fails, and with no checkout the check is a WARN. `kit refresh-data` lists stale sources. The doctor header prints the kit build SHA.

If a step fails and its fix hint doesn't work, that is a kit bug. Dogfood Captain files it (see `DOGFOOD.md`). Other agents ask their human to file it.
