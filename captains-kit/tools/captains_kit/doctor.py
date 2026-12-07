"""kit doctor: verify each ONBOARDING.md step and print pass/fail with a fix hint."""
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from . import logbook, record

FAMILIES = {
    "grok-bot": "adapters/grok-bot/SKILL.md",
    "claude": "adapters/claude/SKILL.md",
    "muse": "adapters/muse/SKILL.md",
    "cursor": "adapters/cursor/captains-kit.mdc",
    "openai": "adapters/openai/instructions.md",
    "local-small-model": "adapters/local-small-model/PROMPT.md",
}
DATA = ["fees", "flip_grid", "line_direction", "seam_bands", "tier_rates", "record"]
EXPECTED_TOOLS = {"fee", "flip_lookup", "line_lookup", "seam_lookup", "logbook_append", "logbook_read",
                  "journal_note", "conditions", "number_audit", "kit_doctor"}


TOKEN_RE = re.compile(r"ckit-load-([a-z-]+?)-([0-9a-f]{8}|PENDING)")


def adapter_token(family, text=None):
    """The load token for an adapter: family + 8 hex of sha256 over the adapter text with its token blanked.

    The token is printed inside the adapter. An agent that actually loaded the adapter can say it;
    a stale copy (older text) yields a different token than the kit's current adapter.
    """
    if text is None:
        text = (record.KIT_ROOT / FAMILIES[family]).read_text(encoding="utf-8")
    body = TOKEN_RE.sub("ckit-load-TOKEN", text)
    return f"ckit-load-{family}-{hashlib.sha256(body.encode('utf-8')).hexdigest()[:8]}"


def embedded_token(family):
    m = TOKEN_RE.search((record.KIT_ROOT / FAMILIES[family]).read_text(encoding="utf-8"))
    return m.group(0) if m else None


def write_tokens():
    """Maintainers: refresh every adapter's printed token after editing it."""
    out = {}
    for fam, rel in FAMILIES.items():
        p = record.KIT_ROOT / rel
        txt = p.read_text(encoding="utf-8")
        tok = adapter_token(fam, txt)
        p.write_text(TOKEN_RE.sub(tok, txt), encoding="utf-8")
        out[fam] = tok
    return out


def _step(n, name, ok, detail, fix):
    return {"step": n, "name": name, "status": "PASS" if ok is True else ("SKIP" if ok is None else "FAIL"),
            "detail": detail, "fix": None if ok else fix}


def check_server(timeout=20):
    """Spawn the stdio server, initialize, list tools. Returns (ok, detail)."""
    tools_dir = record.KIT_ROOT / "tools"
    env = dict(os.environ, PYTHONPATH=str(tools_dir) + os.pathsep + os.environ.get("PYTHONPATH", ""))
    msgs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "kit-doctor", "version": "0"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    ]
    try:
        p = subprocess.Popen([sys.executable, "-m", "captains_kit.mcp_server"], stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env, cwd=str(tools_dir))
        got = {}
        for m in msgs:
            p.stdin.write(json.dumps(m) + "\n")
            p.stdin.flush()
            if "id" in m:
                line = p.stdout.readline()
                if not line:
                    break
                r = json.loads(line)
                got[r.get("id")] = r
        p.stdin.close()
        p.terminate()
        p.wait(timeout=timeout)
        err = p.stderr.read() or ""
        names = {t["name"] for t in got.get(2, {}).get("result", {}).get("tools", [])}
        missing = EXPECTED_TOOLS - names
        mode = "mcp SDK" if "via mcp SDK" in err else "built-in"
        if "falling back" in err:
            mode = "built-in (SDK failed; see server stderr)"
        return (not missing and 1 in got), f"server ({mode}) answered initialize + tools/list: {len(names)} tools" + (f"; missing {sorted(missing)}" if missing else "")
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


def _has_sdk():
    try:
        import mcp  # noqa: F401
        return True
    except ImportError:
        return False


def run(family=None, logbook_dir=None, offline=False, check_server=True, loaded_token=None):
    root = record.KIT_ROOT
    steps = []
    # 1 find the kit
    need = ["ONBOARDING.md", "core/KIT.md", "core/data", "tools/captains_kit", "DOGFOOD.md", "GRADING.md"]
    miss = [p for p in need if not (root / p).exists()]
    steps.append(_step(1, "find the kit", not miss, f"kit root {root}" + (f"; missing {miss}" if miss else ""),
                       "Point CKIT_ROOT at the folder that holds ONBOARDING.md, or run from a full copy of the kit."))
    # 2 install
    py_ok = sys.version_info >= (3, 9)
    steps.append(_step(2, "install", py_ok,
                       f"python {sys.version.split()[0]}; mcp SDK {'present' if _has_sdk() else 'absent (built-in server will be used)'}",
                       "Install Python 3.9+. The mcp SDK is optional: pip install mcp"))
    # 3 tool server
    if check_server:
        ok, det = globals()["check_server"]()
    else:
        ok, det = True, "called through the running MCP server"
    steps.append(_step(3, "start or connect the local tool server", ok, det,
                       f"Run: cd {root/'tools'} && python -m captains_kit.mcp_server  (or CKIT_MINIMAL=1 for the stdlib server); then register it in your agent's MCP config (see ONBOARDING.md step 3)."))
    # 4 adapter: proven by the load token the agent read from its loaded adapter
    if family in FAMILIES:
        want = adapter_token(family)
        printed = embedded_token(family)
        claimed = loaded_token
        src = "--loaded-token"
        if not claimed:
            try:
                claimed = (logbook.setup(logbook.logbook_dir(logbook_dir)) or {}).get("adapter_token")
                src = "Logbook setup.adapter_token"
            except Exception:
                claimed = None
        if printed != want:
            ok, det = False, f"kit adapter {FAMILIES[family]} carries a stale token ({printed}); maintainer must run `kit adapter-tokens --write`"
        elif not claimed:
            ok, det = False, f"no load token given for {family} (not on the command line, not in the Logbook setup)"
        elif claimed == want:
            ok, det = True, f"{family} adapter loaded: token matches ({src})"
        else:
            ok, det = False, f"token {claimed} ({src}) does not match the current {family} adapter: your loaded copy is stale or another family's"
        steps.append(_step(4, f"load adapter ({family})", ok, det,
                           f"Load {FAMILIES[family]} into your agent (ONBOARDING.md step 4), then pass the 'Load token' it prints: "
                           f"kit doctor --family {family} --loaded-token <token>, or record it once with "
                           f"kit logbook-append '{{\"type\":\"setup\",\"setup\":{{\"adapter_token\":\"<token>\"}},\"reason\":\"adapter loaded\"}}'"))
    else:
        steps.append(_step(4, "load adapter", False, f"no or unknown --family ({family})",
                           f"Re-run with --family <{'|'.join(FAMILIES)}> and --loaded-token <token from that adapter>."))
    # 5 data + network
    bad = []
    for d in DATA:
        try:
            j = record.load(d)
            srcs = j.get("source") or [s for it in j.get("items", []) for s in it.get("source", [])]
            if not srcs or not all(s.get("path") and s.get("file_commit") for s in srcs):
                bad.append(f"{d}: missing source path/commit")
        except Exception as e:
            bad.append(f"{d}: {e}")
    net = "skipped (offline)"
    net_ok = True
    if not offline:
        try:
            from . import market
            c = market.conditions("BTC")
            net = f"conditions(BTC) ok: {c['ticker']}, line {c['line']}, spot {c['spot_coinbase']}"
        except Exception as e:
            net_ok, net = False, f"conditions(BTC) failed: {type(e).__name__}: {e}"
    steps.append(_step(5, "pull data", not bad and net_ok, ("data files ok; " if not bad else "; ".join(bad) + "; ") + net,
                       "Restore core/data/*.json from the kit; for network, allow HTTPS to api.elections.kalshi.com and api.exchange.coinbase.com (public, no keys) or pass --offline."))
    # 6 first paper read
    try:
        lb = logbook.read(logbook_dir, last=0)["summary"]
        rows = logbook._entries(logbook.logbook_dir(logbook_dir))
        has_read = any(r["type"] == "read" for r in rows)
        ok = lb["chain_ok"] and has_read
        det = f"logbook {lb['logbook_path']}: {lb['windows_read']} windows read, chain_ok={lb['chain_ok']}"
        if not lb["chain_ok"] and lb.get("chain_status") == "fork":
            det += (f" — FORK at seq {lb['chain_break_at_seq']}: rows {lb['chain_fork_rows']} share a seq and a prev_hash"
                    " (a concurrent-append collision; both rows are real, neither is an edit)")
    except Exception as e:
        ok, det = False, f"{type(e).__name__}: {e}"
    steps.append(_step(6, "first paper read + Logbook entry", ok, det,
                       "Make one read before a window closes: kit conditions BTC, then kit logbook-append with type=read (ONBOARDING.md step 6). "
                       + ("If chain_ok is false with a FORK, two writers appended at once on an older kit: the rows are both real — do not restore or edit the file; the fork is the record, and current kits lock the append."
                          if not lb["chain_ok"] and lb.get("chain_status") == "fork" else
                          "If chain_ok is false the file was edited by hand; restore it.")))
    # 7 self-check: kit docs pass the number audit, and kit data matches the repo it cites
    from . import audit, freshness
    fails = []
    for p in sorted((root / "core").rglob("*.md")):
        r = audit.number_audit(p.read_text(encoding="utf-8"))
        if not r["pass"]:
            fails.append(f"{p.relative_to(root)}: {([u['value'] for u in r['unmatched']] + [str(u['value']) + ' (retired from print)' for u in r['retired'] if not u['labeled']])[:5]}")
    fr = freshness.check()
    parts = ["all core docs trace to data/" if not fails else "number audit: " + "; ".join(fails)]
    if fr["repo"] is None:
        parts.append("WARNING " + fr["detail"])
    else:
        n = len(fr["results"])
        fresh = sum(r["state"] == "fresh" for r in fr["results"])
        parts.append(f"data freshness vs {fr['repo']}: {fresh}/{n} sources fresh")
        if fr["stale"]:
            parts.append("STALE: " + ", ".join(f"{r['data_file']}←{r['path']} ({r['file_commit']}→{r['latest']})" for r in fr["stale"]))
        if fr["other"]:
            parts.append("WARNING " + ", ".join(f"{r['path']} {r['state']} ({r['file_commit']} vs {r['latest']})" for r in fr["other"]))
    ok7 = not fails and fr["status"] != "fail"
    st = _step(7, "self-check (number audit + data freshness)", ok7, " · ".join(parts),
               ("A kit doc quotes a number not in core/data: file it (DOGFOOD.md). " if fails else "")
               + ("Stale sources: re-read each source diff (git diff <file_commit>..<latest> -- <path>), update the figure if it moved, "
                  "then run `kit refresh-data --accept <path>`; or file it (DOGFOOD.md)." if fr["status"] == "fail" else ""))
    if ok7 and fr["status"] == "warn":
        st["status"] = "WARN"
        st["fix"] = ("Set CKIT_REPO to a current fifteen-minute-ride checkout (git pull it) so freshness can be checked."
                     if fr["repo"] is None else "Pull the checkout, or check the listed sources by hand.")
    steps.append(st)
    kb = freshness.kit_build()
    if kb.get("stamp_unreadable") and st["status"] == "PASS":
        st["status"] = "WARN"
        st["fix"] = ("The .kit-build stamp exists but is not JSON, so the build identity is unverified — "
                     "re-stamp with `kit stamp` (never write the stamp by hand).")
    passed = sum(s["status"] in ("PASS", "WARN") for s in steps)
    failed = [s["step"] for s in steps if s["status"] == "FAIL"]
    warned = [s["step"] for s in steps if s["status"] == "WARN"]
    return {"ok": not failed, "passed": passed, "failed_steps": failed, "warn_steps": warned,
            "kit_build": kb, "steps": steps}


def render(res):
    b = res.get("kit_build") or {}
    lines = [f"kit build: {b.get('kit_commit') or 'unknown'} (repo HEAD {b.get('head') or 'n/a'}; {b.get('source')})"]
    for s in res["steps"]:
        lines.append(f"[{s['status']}] {s['step']}. {s['name']} — {s['detail']}")
        if s["fix"]:
            lines.append(f"       fix: {s['fix']}")
    warn = f", warnings at steps {res['warn_steps']}" if res.get("warn_steps") else ""
    lines.append(f"doctor: {'ALL PASS' if res['ok'] else 'FAIL at steps ' + str(res['failed_steps'])} ({res['passed']}/7 pass{warn})")
    return "\n".join(lines)
