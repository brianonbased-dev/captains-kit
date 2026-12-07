"""The local-model reference runner (issue #587 item 3): a shell-less
model's host loop speaks JSON lines; the runner answers from the kit's
own registry and never crashes on a bad line."""
import json
import types
from pathlib import Path

RUNNER = Path(__file__).resolve().parents[2] / "adapters" / "local-small-model" / "runner.py"
# exec, not import: an import would write __pycache__ beside the adapter,
# and the kit-text lint reads every file under adapters/ as text.
runner = types.ModuleType("ckit_local_runner")
runner.__dict__["__file__"] = str(RUNNER)
exec(compile(RUNNER.read_text(encoding="utf-8"), str(RUNNER), "exec"), runner.__dict__)


def test_runner_answers_a_tool_call():
    out = runner.handle(json.dumps({"tool": "xlate", "args": {"text": "9x to 4x"}}))
    assert out["ok"] is True and out["result"]["direction"] == "gained"


def test_runner_answers_errors_as_json():
    assert runner.handle(json.dumps({"tool": "nope", "args": {}}))["ok"] is False
    assert runner.handle("not json")["ok"] is False
    assert runner.handle(json.dumps({"args": {}}))["ok"] is False
