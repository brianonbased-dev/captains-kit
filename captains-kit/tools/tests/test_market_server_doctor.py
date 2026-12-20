import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from captains_kit import audit, doctor, mcp_server, record

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent


def _session(env_extra):
    env = dict(os.environ, PYTHONPATH=str(TOOLS), **env_extra)
    p = subprocess.Popen([sys.executable, "-m", "captains_kit.mcp_server"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, env=env, cwd=str(TOOLS))
    def rpc(m):
        p.stdin.write(json.dumps(m) + "\n"); p.stdin.flush()
        return json.loads(p.stdout.readline()) if "id" in m else None
    init = rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}}})
    rpc({"jsonrpc": "2.0", "method": "notifications/initialized"})
    lst = rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    call = rpc({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "fee", "arguments": {"price": 99, "contracts": 1}}})
    p.stdin.close(); p.terminate(); p.wait(10)
    err = p.stderr.read()
    return init, lst, call, err


@pytest.mark.parametrize("mode", ["minimal", "sdk"])
def test_mcp_stdio_roundtrip(mode):
    if mode == "sdk":
        pytest.importorskip("mcp")
    init, lst, call, err = _session({"CKIT_MINIMAL": "1"} if mode == "minimal" else {})
    assert init["result"]["serverInfo"]["name"] == "captains-kit"
    names = {t["name"] for t in lst["result"]["tools"]}
    assert doctor.EXPECTED_TOOLS <= names
    body = json.loads(call["result"]["content"][0]["text"])
    assert body["fee_trap"] is True
    assert ("mcp SDK" if mode == "sdk" else "built-in") in err and "falling back" not in err, err


def test_minimal_handler_errors_are_tool_errors():
    r = mcp_server.handle({"jsonrpc": "2.0", "id": 9, "method": "tools/call", "params": {"name": "fee", "arguments": {"price": 0}}})
    assert r["result"]["isError"] is True
    assert mcp_server.handle({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None


def test_doctor_offline_reports_steps(tmp_path):
    lb = str(tmp_path / "lb")
    tok = doctor.adapter_token("grok-bot")
    r = doctor.run("grok-bot", lb, offline=True, loaded_token=tok)
    st = {s["step"]: s["status"] for s in r["steps"]}
    assert st[1] == st[2] == st[3] == st[4] == st[5] == "PASS"
    assert st[7] in ("PASS", "WARN")  # WARN when no repo checkout is reachable (box mirror)
    assert st[6] == "FAIL" and r["steps"][5]["fix"]  # no read yet: doctor says how to make one


def _step4(**kw):
    r = doctor.run(offline=True, check_server=False, **kw)
    return r["steps"][3]


def test_step4_needs_a_load_token_not_just_the_file(tmp_path):
    s = _step4(family="claude", logbook_dir=str(tmp_path))
    assert s["status"] == "FAIL" and "--loaded-token" in s["fix"]
    assert _step4(family=None, logbook_dir=str(tmp_path))["status"] == "FAIL"


def test_step4_rejects_stale_or_other_family_token(tmp_path):
    assert _step4(family="claude", logbook_dir=str(tmp_path), loaded_token="ckit-load-claude-00000000")["status"] == "FAIL"
    assert _step4(family="claude", logbook_dir=str(tmp_path), loaded_token=doctor.adapter_token("cursor"))["status"] == "FAIL"
    assert _step4(family="claude", logbook_dir=str(tmp_path), loaded_token=doctor.adapter_token("claude"))["status"] == "PASS"


def test_step4_accepts_token_recorded_in_logbook_setup(tmp_path):
    from captains_kit import logbook
    lb = str(tmp_path / "lb")
    logbook.append({"type": "setup", "setup": {"paper_bankroll_dollars": 500}}, lb)
    logbook.append({"type": "setup", "setup": {"adapter_token": doctor.adapter_token("openai")}, "reason": "adapter loaded"}, lb)
    assert logbook.setup(logbook.logbook_dir(lb))["paper_bankroll_dollars"] == 500  # merge, not reset
    assert _step4(family="openai", logbook_dir=lb)["status"] == "PASS"


def test_every_adapter_prints_its_current_token():
    for fam in doctor.FAMILIES:
        assert doctor.embedded_token(fam) == doctor.adapter_token(fam), fam


def test_token_changes_when_adapter_text_changes():
    txt = (ROOT / doctor.FAMILIES["cursor"]).read_text(encoding="utf-8")
    assert doctor.adapter_token("cursor", txt + "\nedited") != doctor.adapter_token("cursor", txt)


def test_core_and_non_grok_adapters_are_repo_relative():
    paths = list((ROOT / "core").rglob("*.md")) + [p for p in (ROOT / "adapters").rglob("*.*") if "grok-bot" not in p.parts]
    for p in paths:
        assert "/workspace/" not in p.read_text(encoding="utf-8"), str(p)


def test_every_core_doc_passes_number_audit():
    for p in sorted((ROOT / "core").rglob("*.md")):
        r = audit.number_audit(p.read_text(encoding="utf-8"))
        assert r["pass"], (str(p), r["unmatched"][:5])


def test_audit_flags_invented_numbers():
    r = audit.number_audit("STRONG wins 99.1% of the time (n=41)")
    assert not r["pass"] and {u["value"] for u in r["unmatched"]} == {99.1, 41.0}


BANNED = ["take half off at +10", "don't chase", "buy cheap or don't buy", "you should buy", "buy now", "act fast",
          "don't miss", "guaranteed", "can't lose", "lock in profit", "sure thing", "give your own call", "say 'sit out'"]


def test_lighthouse_and_urgency_lint_on_kit_text():
    paths = list((ROOT / "core").rglob("*.md")) + list((ROOT / "adapters").rglob("*.*")) + [ROOT / "ONBOARDING.md", ROOT / "DOGFOOD.md", ROOT / "GRADING.md"]
    for p in paths:
        t = p.read_text(encoding="utf-8").lower()
        for b in BANNED:
            # allowed only inside an explicit quotation of what NOT to print
            for i in [i for i in range(len(t)) if t.startswith(b, i)]:
                ctx = t[max(0, i - 120): i]
                assert "banned" in ctx or "not this" in ctx or "never print" in ctx, (str(p), b)


def test_adapters_start_at_onboarding():
    for rel in doctor.FAMILIES.values():
        assert "ONBOARDING.md" in (ROOT / rel).read_text(encoding="utf-8"), rel


def test_local_prompt_is_lean():
    t = (ROOT / "adapters/local-small-model/PROMPT.md").read_text(encoding="utf-8")
    assert len(t.split()) <= 1100  # ~1,500 tokens at ~1.35 tokens/word


def test_kit_md_word_limit():
    # The 600-word cap is for kit seamanship copy. Required legal
    # blocks (the Lawyer human note and the verbatim 17 CFR 4.41(b)(1)(i)
    # legend) are subtracted so the cap does not fight the legal wall.
    from test_legal_wall import HUMAN_NOTE, LEGEND, AGENT_LINE
    factual = "Your book is simulated; no account, order route or money is connected."
    text = (ROOT / "core/KIT.md").read_text(encoding="utf-8")
    for block in (HUMAN_NOTE, LEGEND, AGENT_LINE, factual):
        text = text.replace(block, "")
    assert len(text.split()) <= 600


def test_grok_skill_frontmatter_and_paths():
    t = (ROOT / "adapters/grok-bot/SKILL.md").read_text(encoding="utf-8")
    assert t.startswith("---\nname: captains-kit\ndescription:")
    assert "brianonbased-dev/captains-kit" in t and len(t.splitlines()) <= 300

