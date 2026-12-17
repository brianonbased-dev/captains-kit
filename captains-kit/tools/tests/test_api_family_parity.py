"""The kit_doctor tool schema must offer every family doctor knows.

Regression guard for issue #194: api.py hand-kept a five-family enum after
the muse family registered in doctor.FAMILIES, so a strict MCP client could
reject family=muse even though the doctor itself accepts it.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from captains_kit import api, doctor


def test_kit_doctor_schema_enum_matches_doctor_families():
    enum = api.TOOLS["kit_doctor"]["schema"]["properties"]["family"]["enum"]
    assert list(enum) == list(doctor.FAMILIES)


def test_openai_tools_json_carries_the_same_enum():
    import json
    tools = json.loads((Path(__file__).resolve().parents[2] / "adapters" / "openai" / "tools.json").read_text())
    doc = next(t for t in tools["tools"] if t["name"] == "kit_doctor")
    enum = doc["parameters"]["properties"]["family"]["enum"]
    assert list(enum) == list(doctor.FAMILIES)


def test_openai_tools_json_matches_the_registry():
    """Issue #251: tools.json is hand-kept and drifted — it missed `xlate`
    when the registry gained it, so OpenAI-family agents never saw the tool.
    The generated-from-api.py file must carry exactly the registry's names."""
    import json
    tools = json.loads((Path(__file__).resolve().parents[2] / "adapters" / "openai" / "tools.json").read_text())
    names = [t["name"] for t in tools["tools"]]
    # conditions is stubbed in the registry (no venue fetch) but is not
    # offered to OpenAI apps (Lawyer: remove it from tools.json).
    assert "conditions" in api.TOOLS
    assert "conditions" not in names
    assert names == [n for n in api.TOOLS if n != "conditions"]
