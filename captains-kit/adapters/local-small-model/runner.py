#!/usr/bin/env python3
"""The kit's tiny reference runner for a local model with no shell.

A bare local model (Ollama, LM Studio, llama.cpp served raw) has no
shell and no MCP client: it can only emit text. The HOST program is
the loop. This runner is that loop's kit half, deliberately small:

  host -> runner:  one JSON object per line on stdin
                   {"tool": "conditions", "args": {"ticker": "BTC"}}
  runner -> host:  one JSON object per line on stdout
                   {"ok": true, "result": {...}}  or
                   {"ok": false, "error": "..."}

The host shows the model the tool list (adapters/openai/tools.json is
the ready function schema for the same 13 tools), the model answers
with the JSON line it wants run, the host pipes it here and feeds the
result back. Everything executes on this machine, through the same
registry the CLI and the MCP server serve; Logbook data never leaves.

Run:  python3 runner.py        (PYTHONPATH is set up by the file)
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

from captains_kit import api  # noqa: E402


def handle(line):
    try:
        req = json.loads(line)
        name, args = req["tool"], req.get("args") or {}
    except Exception as e:  # noqa: BLE001 - a bad line is an answer, not a crash
        return {"ok": False, "error": f"bad request line: {type(e).__name__}: {e}"}
    try:
        return {"ok": True, "result": api.call(name, args)}
    except Exception as e:  # noqa: BLE001 - the tool's refusal is the model's to read
        return {"ok": False, "error": f"{type(e).__name__}: {e}"}


def main():
    for line in sys.stdin:
        if line.strip():
            print(json.dumps(handle(line), ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
