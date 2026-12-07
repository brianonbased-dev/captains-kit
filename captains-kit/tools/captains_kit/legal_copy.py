"""Verbatim 17 CFR 4.41(b)(1)(i) legend and the #913 human note.

The strings are loaded from captains-kit/core/*.md so the kit, the
poster, and the tests share one copy of each required text.
"""
from pathlib import Path

_CORE = Path(__file__).resolve().parents[2] / "core"


def _boxed(name: str) -> str:
    text = (_CORE / name).read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith("> "):
            return line[2:]
    raise RuntimeError(f"no blockquoted statement in core/{name}")


CFTC_441_LEGEND = _boxed("CFTC-4.41-LEGEND.md")
HUMAN_NOTE = _boxed("HUMAN-NOTE.md")
NOTICE = HUMAN_NOTE + "\n\n" + CFTC_441_LEGEND
