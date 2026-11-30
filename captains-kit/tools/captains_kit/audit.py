"""number_audit(text): every rate-like number in a text must trace to core/data or to arithmetic shown.

Mechanical, not a judge. It extracts percentages and n= counts and checks that each value
appears somewhere in core/data/*.json. Unmatched numbers are returned for a human to check.
Cent prices, dollar prices and times are ignored (they come from posts, not the record).

A number that matches a row the engine retired from print (`retired_from_print` in
core/data, e.g. STRONG 3min 93.3% / n=104) is reported under `retired`, with the row's
label and citation, and fails the audit: the record keeps it, the channel no longer
quotes it, so a draft must not either. Retired wins over traceable.
The one exception is record-keeping: a hit on a line that itself says the figure was
retired from print (e.g. the kit's own tier table) is still listed, with labeled=true,
but does not fail the audit.
"""
import json
import re

from . import record

PCT = re.compile(r"(?<![\w.])(\d{1,3}(?:\.\d+)?)\s?%")
BARE_COUNT = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+)(?![\d%])")
OF_COUNT = re.compile(r"(?<![\w.])(\d[\d,]*)\s+of\s+(\d[\d,]*)")
SCOPE = ("digit-match against core/data/*.json: a pass means every extracted percentage and n= "
         "count's digits appear somewhere in the record. It is NOT a claim verification — an "
         "invented claim whose digits happen to exist passes the match. Bare counts the record "
         "does not carry are listed under `unchecked`, never silently passed.")
SKIP_KEYS = {"source", "lines", "file_commit", "main_commit", "path", "repo", "period", "rows_keys",
             "period_mst_round_close", "cutoff", "frozen", "missing"}  # dates and prose, not rates
LABELED = re.compile(r"retired\b.{0,60}?\bfrom print", re.I)
NEQ = re.compile(r"\bn\s?[=≈~]\s?(\d{1,3}(?:,\d{3})*|\d+)")


def _values():
    vals = set()

    def walk(x):
        if isinstance(x, bool):
            return
        if isinstance(x, (int, float)):
            vals.add(round(float(x), 4))
            vals.add(round(float(x) * 100, 4))
        elif isinstance(x, str):
            for m in re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", x):
                vals.add(round(float(m.replace(",", "")), 4))
        elif isinstance(x, list):
            for i in x:
                walk(i)
        elif isinstance(x, dict):
            for k, v in x.items():
                if k in SKIP_KEYS:
                    continue
                walk(v)
    for p in sorted(record.DATA_DIR.glob("*.json")):
        walk(json.loads(p.read_text(encoding="utf-8")))
    return vals


def _retired():
    """{(kind, value): row} for every retired row: its rate as a pct, its n as an n."""
    out = {}
    for _, row in record.retired_rows():
        if row.get("rate_pct") is not None:
            out[("pct", round(float(row["rate_pct"]), 4))] = row
        if row.get("n") is not None:
            out[("n", round(float(row["n"]), 4))] = row
    return out


def number_audit(text, allow=()):
    vals = _values() | {round(float(a), 4) for a in allow}
    retired = _retired()
    found, unmatched, flagged = [], [], []
    for rx, kind in ((PCT, "pct"), (NEQ, "n")):
        for m in rx.finditer(text or ""):
            v = round(float(m.group(1).replace(",", "")), 4)
            found.append({"kind": kind, "value": v, "at": m.start()})
            line = (text.count("\n", 0, m.start()) + 1)
            context = text[max(0, m.start() - 40): m.end() + 20].replace("\n", " ")
            row = retired.get((kind, v))
            if row is not None:
                ret = row["retired_from_print"]
                flagged.append({"kind": kind, "value": v, "line": line, "context": context,
                                "row": f"{row.get('tier')} {row.get('slot')}".strip(),
                                "label": ret.get("label") or record.RETIRED_LABEL,
                                "source": ret.get("source"),
                                "final_handling": ret.get("final_handling")})
            elif v not in vals:
                unmatched.append({"kind": kind, "value": v, "line": line, "context": context})
    # A retired rate written bare ("93.3 at 3min", no % sign) is still that rate.
    hit_at = {(f["kind"], f["value"], f["line"]) for f in flagged}
    for (kind, v), row in retired.items():
        if kind != "pct" or float(v).is_integer():
            continue  # bare integers are too common to call a rate
        for m in re.finditer(r"(?<![\w.,])" + re.escape(f"{v:g}") + r"(?![\d%]|\s%|\.\d)", text or ""):
            line = text.count("\n", 0, m.start()) + 1
            if (kind, v, line) in hit_at:
                continue
            ret = row["retired_from_print"]
            found.append({"kind": "bare", "value": v, "at": m.start()})
            flagged.append({"kind": "bare", "value": v, "line": line,
                            "context": text[max(0, m.start() - 40): m.end() + 20].replace("\n", " "),
                            "row": f"{row.get('tier')} {row.get('slot')}".strip(),
                            "label": ret.get("label") or record.RETIRED_LABEL,
                            "source": ret.get("source"),
                            "final_handling": ret.get("final_handling")})
    lines = (text or "").split("\n")
    for f in flagged:
        f["labeled"] = bool(LABELED.search(lines[f["line"] - 1]))
    # Bare counts (#231): a figure like "1,940 rounds" or "913 of 2,467"
    # is a claim too, but the pct/n= extractors never see it. Extract
    # comma-grouped integers and "X of Y" counts that the pct/n= spans
    # don't already cover; a count the record carries is sourced, and
    # one it doesn't is reported under `unchecked` — listed, not passed
    # over in silence. Unchecked counts do not fail the audit: the real
    # posts carry counts the kit never claimed to source.
    covered = [(m.start(), m.end()) for rx in (PCT, NEQ) for m in rx.finditer(text or "")]
    unchecked, seen_counts = [], set()
    bare = [(m.start(1), m.group(1)) for m in BARE_COUNT.finditer(text or "")]
    bare += [(m.start(g), m.group(g)) for m in OF_COUNT.finditer(text or "") for g in (1, 2)]
    for at, raw in sorted(bare):
        if any(s <= at < e for s, e in covered):
            continue
        v = round(float(raw.replace(",", "")), 4)
        if v in seen_counts or v < 100:
            continue
        seen_counts.add(v)
        if v not in vals:
            unchecked.append({"kind": "count", "value": v, "line": (text.count("\n", 0, at) + 1),
                              "context": text[max(0, at - 40): at + len(raw) + 20].replace("\n", " "),
                              "note": "no kit data file carries this count; the kit cannot source it"})
    checked = len(found)
    bad = len(unmatched) + sum(1 for f in flagged if not f["labeled"])
    return {"checked": checked, "unmatched": unmatched, "retired": flagged,
            "unchecked": unchecked, "scope": SCOPE,
            "pass": not bad,
            "pass_rate": 1.0 if not checked else round((checked - bad) / checked, 4)}
