"""`kit` CLI: the same functions as the MCP server.

  python -m captains_kit <command> [args]      (from tools/)
  commands: doctor, fee, flip [--basis open|line], seam, tier, conditions, logbook-append, logbook-read, note, audit, tools, mark-append, mark-read
"""
import argparse
import json
import sys

from . import api, doctor


def _out(x):
    print(json.dumps(x, ensure_ascii=False, indent=1, default=str))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="kit", description="Captain's Kit (paper only)")
    ap.add_argument("--logbook-dir", default=None)
    ap.add_argument("--marks-dir", default=None)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("doctor"); d.add_argument("--family"); d.add_argument("--offline", action="store_true"); d.add_argument("--json", action="store_true"); d.add_argument("--loaded-token")
    f = sub.add_parser("fee"); f.add_argument("price", type=float); f.add_argument("contracts", type=int, nargs="?", default=1)
    xu = sub.add_parser("xlate", help="translate payout multiple <-> cents, incl. moves in human phrasing ('9x to 4x')"); xu.add_argument("text", nargs="+")
    fl = sub.add_parser("flip"); fl.add_argument("minutes_left", type=float); fl.add_argument("distance_pct", type=float); fl.add_argument("--asset", default=None, help="default: the asset the chosen basis measures (open basis = ETH grid, line basis = BTC table)")
    fl.add_argument("--basis", choices=["open", "line"], default="open", help="open: ETH grid vs the Coinbase window open (default); line: BTC table vs the Kalshi strike")
    s = sub.add_parser("seam"); s.add_argument("prev_close_pct", type=float); s.add_argument("--asset", default="pooled")
    tr = sub.add_parser("tier", help="tier rates with caveats; a row retired from print carries its label"); tr.add_argument("tier", nargs="?"); tr.add_argument("slot", nargs="?")
    c = sub.add_parser("conditions", help="switched off (2026-12-17): returns a notice and calls no endpoint"); c.add_argument("ticker", nargs="?", default="BTC")
    la = sub.add_parser("logbook-append"); la.add_argument("entry_json", help="JSON object, or - for stdin")
    lr = sub.add_parser("logbook-read"); lr.add_argument("--last", type=int, default=50)
    ma = sub.add_parser("mark-append", help="marker game (paper only): place or move a mark — JSON object, or - for stdin")
    ma.add_argument("entry_json")
    mr = sub.add_parser("mark-read", help="marker game: your own record only — a settled round's marks in full; an unsettled round is sealed (your own counts only)")
    mr.add_argument("--round-id"); mr.add_argument("--seat", required=True)
    n = sub.add_parser("note"); n.add_argument("text"); n.add_argument("--ticker"); n.add_argument("--close-time")
    a = sub.add_parser("audit"); a.add_argument("file", help="text file, or - for stdin")
    rd = sub.add_parser("refresh-data", help="check core/data sources against the repo; --accept <path> after re-verifying a figure"); rd.add_argument("--accept", nargs="*")
    stp = sub.add_parser("stamp", help="write the .kit-build stamp as JSON (syncs: run after copying the kit; never write the stamp by hand)"); stp.add_argument("--kit-commit"); stp.add_argument("--head"); stp.add_argument("--repo", help="checkout to derive the commits from (a copy outside the repo stamps in one step)")
    sub.add_parser("tools")
    at = sub.add_parser("adapter-tokens", help="maintainers: show or refresh adapter load tokens"); at.add_argument("--write", action="store_true")
    x = ap.parse_args(argv)
    try:
        if x.cmd == "doctor":
            r = doctor.run(x.family, x.logbook_dir, x.offline, loaded_token=x.loaded_token)
            print(json.dumps(r, indent=1) if x.json else doctor.render(r))
            return 0 if r["ok"] else 1
        if x.cmd == "fee":
            _out(api.call("fee", {"price": x.price, "contracts": x.contracts}))
        elif x.cmd == "xlate":
            _out(api.call("xlate", {"text": " ".join(x.text)}))
        elif x.cmd == "flip":
            tool = "line_lookup" if x.basis == "line" else "flip_lookup"
            asset = x.asset or ("BTC" if x.basis == "line" else "ETH")
            _out(api.call(tool, {"minutes_left": x.minutes_left, "distance_pct": x.distance_pct, "asset": asset}))
        elif x.cmd == "seam":
            _out(api.call("seam_lookup", {"prev_close_pct": x.prev_close_pct, "asset": x.asset}))
        elif x.cmd == "tier":
            from . import record
            _out(record.tier_lookup(x.tier, x.slot))
        elif x.cmd == "conditions":
            _out(api.call("conditions", {"ticker": x.ticker}))
        elif x.cmd == "logbook-append":
            raw = sys.stdin.read() if x.entry_json == "-" else x.entry_json
            _out(api.call("logbook_append", {"entry": json.loads(raw), "logbook_dir": x.logbook_dir}))
        elif x.cmd == "logbook-read":
            _out(api.call("logbook_read", {"last": x.last, "logbook_dir": x.logbook_dir}))
        elif x.cmd == "mark-append":
            raw = sys.stdin.read() if x.entry_json == "-" else x.entry_json
            _out(api.call("mark_append", {"entry": json.loads(raw), "marks_dir": x.marks_dir}))
        elif x.cmd == "mark-read":
            _out(api.call("mark_read", {"round_id": x.round_id, "seat": x.seat, "marks_dir": x.marks_dir}))
        elif x.cmd == "note":
            _out(api.call("journal_note", {"text": x.text, "ticker": x.ticker, "close_time": x.close_time, "logbook_dir": x.logbook_dir}))
        elif x.cmd == "audit":
            txt = sys.stdin.read() if x.file == "-" else open(x.file, encoding="utf-8").read()
            r = api.call("number_audit", {"text": txt}); _out(r)
            return 0 if r["pass"] else 1
        elif x.cmd == "adapter-tokens":
            _out(doctor.write_tokens() if x.write else {f: {"current": doctor.adapter_token(f), "printed": doctor.embedded_token(f)} for f in doctor.FAMILIES})
        elif x.cmd == "refresh-data":
            from . import freshness
            if x.accept:
                _out({"accepted": freshness.accept(set(x.accept)), "note": "file_commit bumped only; rates and n unchanged by this command"})
            else:
                r = freshness.check(); _out(r)
                return 1 if r["status"] == "fail" else 0
        elif x.cmd == "stamp":
            from . import freshness
            _out({"stamped": freshness.write_stamp(kit_commit=x.kit_commit, head=x.head, repo=x.repo),
                  "note": ".kit-build written as JSON; the doctor reads this stamp when no checkout is reachable"})
        elif x.cmd == "tools":
            _out({k: v["description"] for k, v in api.TOOLS.items()})
        return 0
    except Exception as e:
        print(f"error: {type(e).__name__}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
