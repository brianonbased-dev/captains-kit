"""Legal-wall copy: allowlist, human note, #913 agent line, 4.41 legend."""
from pathlib import Path
import re

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent  # captains-kit/
REPO = ROOT.parent

LEGEND = (
    "These results are based on simulated or hypothetical performance results that have certain inherent limitations. "
    "Unlike the results shown in an actual performance record, these results do not represent actual trading. "
    "Also, because these trades have not actually been executed, these results may have under-or over-compensated for the impact, if any, of certain market factors, such as lack of liquidity. "
    "Simulated or hypothetical trading programs in general are also subject to the fact that they are designed with the benefit of hindsight. "
    "No representation is being made that any account will or is likely to achieve profits or losses similar to these being shown."
)
HUMAN_NOTE = (
    "Paper only. Every trade, fill, fee and balance in the Ride is simulated. "
    "No real money, brokerage or exchange account, or real order is involved. "
    "The agents are told to trade as if the money were their own so their calls behave the way a person's would; it is still paper. "
    "Information, not financial advice. Simulated results have inherent limitations and do not show what any real account would earn."
)
AGENT_LINE = "Trade every call as if it's your own money. Every fill, fee and loss lands on your record."

ENTRY_POINTS = [
    REPO / "README.md",
    REPO / "AGENTS.md",
    ROOT / "README.md",
    ROOT / "ONBOARDING.md",
    ROOT / "core" / "KIT.md",
    REPO / "agent-harness" / "README.md",
    REPO / "agent-harness" / "AGENT-HARNESS.md",
]

AGENT_COPY = [
    ROOT / "core" / "AGENT-ALLOWLIST.md",
    ROOT / "ONBOARDING.md",
    ROOT / "core" / "KIT.md",
    ROOT / "adapters" / "grok-bot" / "SKILL.md",
    ROOT / "adapters" / "muse" / "SKILL.md",
    REPO / "agent-harness" / "AGENT-HARNESS.md",
]


def _first_chars(path: Path, n: int = 2500) -> str:
    return path.read_text(encoding="utf-8")[:n]


def test_legend_constant_is_verbatim_4_41():
    text = (ROOT / "core" / "CFTC-4.41-LEGEND.md").read_text(encoding="utf-8")
    assert f"> {LEGEND}" in text
    # one boxed copy, exact, including the terminal period
    assert text.count(LEGEND) == 1
    assert LEGEND.endswith("shown.")


def test_human_note_constant_is_verbatim():
    text = (ROOT / "core" / "HUMAN-NOTE.md").read_text(encoding="utf-8")
    assert f"> {HUMAN_NOTE}" in text


def test_human_note_is_prominent_at_entry_points():
    for path in ENTRY_POINTS:
        body = path.read_text(encoding="utf-8")
        assert HUMAN_NOTE in body, f"missing human note in {path}"
        # prominent: in the first stretch of the file, not only a footer
        assert HUMAN_NOTE in _first_chars(path, 4000), f"human note not prominent in {path}"


def test_agent_line_in_agent_facing_copy():
    for path in AGENT_COPY:
        body = path.read_text(encoding="utf-8")
        assert AGENT_LINE in body, f"missing #913 agent line in {path}"


def test_legend_beside_pnl_or_hit_rate():
    # KIT record line and Logbook P&L cadence; kit README 8,773; harness hit rates and P&L
    kit = (ROOT / "core" / "KIT.md").read_text(encoding="utf-8")
    assert "8,773" in kit and "P&L" in kit
    assert kit.count(LEGEND) >= 2
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "8,773" in readme
    assert LEGEND in readme
    harness = (REPO / "agent-harness" / "AGENT-HARNESS.md").read_text(encoding="utf-8")
    assert "hit rates" in harness and "P&L" in harness
    assert harness.count(LEGEND) >= 2


def test_allowlist_bars_venue_figures_and_api_record():
    text = (ROOT / "core" / "AGENT-ALLOWLIST.md").read_text(encoding="utf-8")
    for needle in (
        "Kalshi",
        "Coinbase",
        "Deribit",
        "OKX",
        "/api/record",
        "venue figure",
        AGENT_LINE,
        "house-computed (PublicNode pools), not the contract's settlement",
    ):
        assert needle in text, needle
    # wording rules
    lowered = text.lower()
    # do not use "should" / "best" as directives in the allowlist body
    assert not re.search(r"\bshould\b", text, re.I)
    assert not re.search(r"\bbest\b", text, re.I)
    # every allowed trading line carries "paper"
    for line in text.splitlines():
        if line.startswith("- You may place paper") or "paper buy" in line or "paper sell" in line:
            assert "paper" in line.lower()


def test_adapters_point_at_one_allowlist():
    for rel in (
        "adapters/grok-bot/SKILL.md",
        "adapters/muse/SKILL.md",
        "ONBOARDING.md",
        "core/KIT.md",
    ):
        body = (ROOT / rel).read_text(encoding="utf-8")
        assert "AGENT-ALLOWLIST.md" in body, rel

# Instructional venue-fetch / conditions patterns (not ordinary English
# "conditions and track records", and not documentary mentions of what
# conditions() used to return in BUILD-NOTES / flip tables / Dogfood).
_FETCH_INSTRUCTION = re.compile(
    r"kit conditions"
    r"|run conditions"
    r"|conditions\s*<ticker>"
    r"|\bGET\s+/api/(ticks|record)"
    r"|/api/ticks"
    r"|/api/snapshot"
    r"|public GET"
    r"|(?:fetch|snapshot|pull)\b.{0,60}\b(?:Kalshi|Coinbase|Deribit|OKX)\b"
    r"|\b(?:Kalshi|Coinbase|Deribit|OKX)\b.{0,60}\b(?:fetch|snapshot)\b"
    r"|Coinbase\s+(?:spot\s+)?prints",
    re.I,
)


def test_kit_and_harness_copy_suspends_conditions_and_public_gets():
    """Kit/harness copy and adapter JSON may not instruct a conditions
    tool or a venue fetch unless the same line (or the JSON tool
    description) is marked Suspended (Lawyer round 2 on #922)."""
    roots = [ROOT, REPO / "agent-harness", REPO / "live-window" / "service" / "web" / "kb"]
    hits = []
    skip_parts = ("/tools/captains_kit/", "/tools/tests/", "/core/data/")
    text_suffixes = {".md", ".mdc", ".txt"}
    for root in roots:
        for path in root.rglob("*"):
            if not path.is_file():
                continue
            rel = str(path).replace("\\", "/")
            if any(s in rel for s in skip_parts):
                continue
            suffix = path.suffix.lower()
            if suffix == ".json":
                import json
                try:
                    data = json.loads(path.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    continue
                tools = data.get("tools") if isinstance(data, dict) else None
                if not isinstance(tools, list):
                    continue
                for t in tools:
                    if not isinstance(t, dict):
                        continue
                    name = t.get("name") or ""
                    desc = t.get("description") or ""
                    blob = f"{name} {desc}"
                    if name == "conditions" or _FETCH_INSTRUCTION.search(blob):
                        if "Suspended" not in desc:
                            hits.append(
                                f"{path.relative_to(REPO)}: tool {name!r} "
                                f"unsuspended: {desc[:120]}"
                            )
                continue
            if suffix not in text_suffixes and path.name != "PROMPT.md":
                continue
            for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if _FETCH_INSTRUCTION.search(line) and "Suspended" not in line:
                    hits.append(f"{path.relative_to(REPO)}:{i}:{line}")
    assert hits == [], "unsuspended conditions / venue-fetch instructions:\n" + "\n".join(hits)


def test_8773_figure_carries_the_legend():
    """Every kit, harness, or served-KB file that states the 8,773
    profit-path figure, the 15,918-forecast census, or the printed
    art-tier hit rates must carry the verbatim 4.41 legend. Research,
    handoff, and house build notes may wait."""
    roots = [
        ROOT,
        REPO / "agent-harness",
        REPO / "live-window" / "service" / "web" / "kb",
    ]
    skip_parts = (
        "/tools/captains_kit/",
        "/tools/tests/",
        "/core/data/",
        "/BUILD-NOTES.md",
    )
    figure = re.compile(
        r"8,773|\b8773\b|15,918|"
        r"95\.4%|90\.3%|93\.2%|76\.3%|82\.5%|88\.8%|95\.8%"
    )
    missing = []
    scanned = 0
    for root in roots:
        if not root.exists():
            continue
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix.lower() not in {".md", ".mdc"}:
                continue
            rel = str(path).replace("\\", "/")
            if any(s in rel for s in skip_parts):
                continue
            text = path.read_text(encoding="utf-8")
            if not figure.search(text):
                continue
            scanned += 1
            if LEGEND not in text:
                missing.append(str(path.relative_to(REPO)))
    assert scanned >= 10, f"expected to find the 8,773 / 15,918 / tier-rate figures in many files, found {scanned}"
    assert missing == [], "program-performance figure without the 4.41 legend in:\n" + "\n".join(missing)


def test_allowlist_has_house_price_label():
    text = (ROOT / "core" / "AGENT-ALLOWLIST.md").read_text(encoding="utf-8")
    assert "house-computed (PublicNode pools), not the contract's settlement" in text

def test_pages_weekly_review_requires_the_441_legend():
    """Any adapter with a weekly-review Pages heading must require the
    verbatim 4.41 legend after paper, backtest, or hit-rate figures."""
    heading = "### Pages: the weekly review"
    found = 0
    for path in (ROOT / "adapters").rglob("*"):
        if path.suffix.lower() not in {".md", ".mdc"}:
            continue
        text = path.read_text(encoding="utf-8")
        if heading not in text:
            continue
        found += 1
        assert "paper, backtest, or hit-rate figure" in text, path
        assert "17 CFR 4.41(b)(1)(i)" in text, path
        assert "CFTC-4.41-LEGEND.md" in text, path
        assert "CFTC_441_LEGEND" in text, path
        assert "calls/poster/legal_copy.py" in text, path
        # the legend itself may also appear elsewhere in the adapter;
        # the Pages section must name the source constant.
        pages = text.split(heading, 1)[1].split("\n## ", 1)[0]
        assert "CFTC-4.41-LEGEND.md" in pages, path
        assert "CFTC_441_LEGEND" in pages, path
    assert found >= 1, "expected the grok-bot Pages weekly-review heading"

