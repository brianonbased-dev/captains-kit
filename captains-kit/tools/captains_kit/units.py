"""Unit translation between the human unit and the machine unit.

Humans ride in **payout multiples** — that is what Coinbase
and Kalshi display ("9x", "4x"). Machines settle in **cents**.
Agents kept guessing between the two (Harbor itself read a
live "bought at 9x, jumped to 4x" backwards on 2026-11-24),
so the conversion lives here, once, with the direction stated
in words instead of left to inference:

    multiple = 100 / price_cents      (the payout on $1)
    price_cents = 100 / multiple

A higher price is a LOWER multiple. When a contract's
multiple falls, the contract **gained** value; when the
multiple rises, it lost value. Every result carries that
rule, and a move (two values) carries the direction computed,
never implied.
"""
import re

RULE = ("multiple = 100 / price_cents (payout on a $1 contract). "
        "A higher price is a lower multiple: a falling multiple "
        "means the contract gained value.")

# The lookbehind matters: '-3x' must not parse as '3x' — a sign
# glued to the number means the mention is not the clean value
# it looks like, and a silent sign flip is the worst guess of all.
_MULT = re.compile(r"(?<![\d.\-+])(\d+(?:\.\d+)?)\s*[xX×]")
_CENT = re.compile(r"(?<![\d.\-+])(\d+(?:\.\d+)?)\s*(?:¢|cents?\b|c\b)")
_DOLLAR = re.compile(r"\$\s*(\d+(?:\.\d+)?)")


def _display(m):
    """Venue-style multiple with enough precision to round-trip:
    1 decimal at 10x and up (a 0.1x step there is a fraction of
    a cent), 2 decimals below 10x (at 1.9x a 0.1x step is ~3c —
    too coarse to hand an agent as 'the' translation)."""
    return f"{m:.1f}x" if m >= 10 else f"{m:.2f}x"


def _flags(price_cents):
    flags = []
    if price_cents >= 99:
        flags.append("fee_trap: at 99-100c the most a contract can "
                     "gain is 1c and fees take more than that")
    if price_cents < 1:
        flags.append("sub_cent: under 1c (a multiple over 100x); "
                     "venues print this as <1c")
    return flags


def from_cents(cents):
    """One price in cents -> both units, exactly."""
    c = float(cents)
    if not (0 < c <= 100):
        raise ValueError(
            f"price {cents}c is outside 0-100c: a contract price "
            "is a share of $1, so give cents in (0, 100] or a "
            "multiple like '9x'")
    m = 100.0 / c
    return {"price_cents": round(c, 4), "price_dollars": round(c / 100.0, 4),
            "multiple": round(m, 4), "multiple_display": _display(m),
            "flags": _flags(c), "rule": RULE}


def from_multiple(multiple):
    """One payout multiple -> both units, exactly."""
    m = float(multiple)
    if not (m > 0):
        raise ValueError(
            f"multiple {multiple} is not positive: give a multiple "
            "like '9x' or a price like '11c' / '$0.11'")
    out = from_cents(100.0 / m)
    out["multiple"] = round(m, 4)
    out["multiple_display"] = _display(m)
    return out


def _tokens(text):
    """Every price/multiple mention in `text`, in order, as
    (kind, value) with kind 'multiple' or 'cents'."""
    found = []
    for match in _MULT.finditer(text):
        found.append((match.start(), "multiple", float(match.group(1))))
    for match in _CENT.finditer(text):
        found.append((match.start(), "cents", float(match.group(1))))
    for match in _DOLLAR.finditer(text):
        found.append((match.start(), "cents", float(match.group(1)) * 100.0))
    found.sort()
    return [(kind, value) for _, kind, value in found]


def _one(kind, value):
    return from_multiple(value) if kind == "multiple" else from_cents(value)


def parse(text):
    """Parse one value or a two-value move out of human phrasing.

    '9x', '11c', '$0.11', '25 cents' -> a single translation.
    'bought at 9x then jumped to 4x' -> both values plus the
    computed direction: value_change_pct on the price, and a
    plain sentence an agent can quote without re-deriving it.
    """
    toks = _tokens(text or "")
    if not toks:
        raise ValueError(
            f"no price or multiple found in {text!r}: give e.g. "
            "'9x', '11c', '$0.11', or a move like '9x to 4x'")
    if len(toks) == 1:
        out = _one(*toks[0])
        out["input"] = text
        return out
    a, b = _one(*toks[0]), _one(*toks[1])
    pa, pb = a["price_cents"], b["price_cents"]
    change = (pb / pa - 1.0) * 100.0
    direction = "gained" if change > 0 else "lost" if change < 0 else "unchanged"
    plain = (f"{a['multiple_display']} -> {b['multiple_display']} is "
             f"{pa:.1f}c -> {pb:.1f}c: the contract {direction} "
             f"{abs(change):.0f}% in value"
             + (" (its payout multiple fell because its price rose)."
                if direction == "gained" else
                " (its payout multiple rose because its price fell)."
                if direction == "lost" else "."))
    return {"input": text, "from": a, "to": b,
            "price_from_cents": pa, "price_to_cents": pb,
            "value_change_pct": round(change, 1),
            "direction": direction, "plain": plain, "rule": RULE}


def xlate(args):
    """The tool entry: {text} to parse, or {multiple} / {cents}
    to convert directly."""
    args = args or {}
    if args.get("text"):
        return parse(str(args["text"]))
    if args.get("multiple") is not None:
        return from_multiple(args["multiple"])
    if args.get("cents") is not None:
        return from_cents(args["cents"])
    raise ValueError("give text to parse (e.g. '9x to 4x'), or a "
                     "multiple, or a price in cents")
