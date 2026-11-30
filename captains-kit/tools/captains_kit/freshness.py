"""Data freshness: does each core/data source still match the repo it cites?

Every source block in core/data/*.json names `path` and `file_commit`, the last commit that
touched that file when the figure was captured. With a repo checkout reachable (CKIT_REPO,
or walking up from the kit to a .git), compare that against `git log -1 --format=%h -- <path>`.

States per source:
  fresh    file_commit is the file's latest commit in the checkout, or that latest commit
           also changed the kit data file (a same-diff refresh can't name its own SHA)
  stale    the file changed after file_commit (the figure may be out of date)
  behind   the checkout is older than the kit's capture (pull the checkout)
  unknown  file_commit isn't in the checkout's history, or the path is gone
With no checkout at all, the check is a warning, not a failure.

Phrase-anchored sources (2026-11-23, #209/#199): a source may carry `phrase`, the
figure-bearing text it cites. For those, freshness is the phrase: the source is
fresh while the cited file still contains the phrase, whatever the commits did
(a header edit that shifts every line no longer stales the kit — #157/#193/#209
were all that break), and stale the moment the phrase is gone, even if the stamps
still match. `lines` is kept as a reading hint only. Sources without a phrase
keep the stamp logic above.
"""
import hashlib
import json
import os
import subprocess
from pathlib import Path

from . import record


def find_repo(root=None):
    env = os.environ.get("CKIT_REPO")
    if env:
        p = Path(env).expanduser()
        return p if (p / ".git").exists() else None
    p = Path(root or record.KIT_ROOT).resolve()
    for d in [p, *p.parents]:
        if (d / ".git").exists():
            return d
    return None


def _git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def _is_ancestor(repo, a, b):
    return _git(repo, "merge-base", "--is-ancestor", a, b)[0] == 0


def _touches(repo, commit, data_file):
    """True when `commit` also changed this kit data file (a commit can't name its own SHA)."""
    rel = os.path.relpath((record.DATA_DIR / data_file).resolve(), Path(repo).resolve())
    rc, out = _git(repo, "show", "--name-only", "--format=", commit)
    return rc == 0 and rel in out.splitlines()


def sources():
    """(data_file, source_dict) for every source block in core/data."""
    out = []
    for p in sorted(record.DATA_DIR.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        blocks = list(d.get("source") or [])
        for it in d.get("items", []):
            blocks += it.get("source", [])
        for s in blocks:
            out.append((p.name, s))
    return out


def _source_file():
    return record.KIT_ROOT / ".kit-source"


def read_source():
    """The .kit-source identity a folder copy carries (#233): repo,
    kit_commit, head, and a sha256 manifest of core/data/*.json,
    written at copy time by `kit stamp` inside the source checkout.
    It lets a copy with no checkout anywhere name its build, stamp
    itself, and prove its data files are the ones that build shipped
    (integrity — currency against the repo still needs a checkout)."""
    p = _source_file()
    if not p.exists():
        return None
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else None
    except ValueError:
        return None


def _data_manifest():
    out = {}
    for p in sorted(record.DATA_DIR.glob("*.json")):
        try:
            rel = p.resolve().relative_to(record.KIT_ROOT.resolve()).as_posix()
        except ValueError:
            rel = f"core/data/{p.name}"  # a data dir outside the kit root (test layouts)
        out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def write_source(kit_commit=None, head=None, repo=None):
    """Write .kit-source into this kit. Commits derive from the
    reachable checkout (or --repo) exactly as write_stamp derives
    them; the manifest hashes THIS kit's data files."""
    repo = repo or find_repo()
    if repo:
        if not kit_commit:
            rel = os.path.relpath(record.KIT_ROOT.resolve(), Path(repo).resolve())
            _, kit_commit = _git(repo, "log", "-1", "--format=%h", "--",
                                 rel if not rel.startswith("..") else "captains-kit")
        if not head:
            _, head = _git(repo, "rev-parse", "--short", "HEAD")
    if not kit_commit:
        raise RuntimeError("no kit commit known — pass --kit-commit, or run inside a checkout of the repo the kit came from")
    data = {"repo": "brianonbased-dev/fifteen-minute-ride", "kit_commit": kit_commit,
            "head": head or None, "data_manifest": _data_manifest()}
    _source_file().write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    return data


def kit_build(repo=None):
    """The kit's build identity: last commit touching the kit dir, plus HEAD; else the .kit-build stamp."""
    repo = repo or find_repo()
    rel = os.path.relpath(record.KIT_ROOT.resolve(), repo.resolve()) if repo else None
    if rel and not rel.startswith(".."):  # the kit lives inside this checkout
        _, kit = _git(repo, "log", "-1", "--format=%h", "--", rel)
        _, head = _git(repo, "rev-parse", "--short", "HEAD")
        return {"kit_commit": kit or None, "head": head or None, "repo": str(repo), "source": "git"}
    stamp = record.KIT_ROOT / ".kit-build"
    if stamp.exists():
        try:
            d = json.loads(stamp.read_text(encoding="utf-8"))
            if not isinstance(d, dict):
                raise ValueError("stamp is not a JSON object")
            d["source"] = ".kit-build stamp (no checkout)"
            return d
        except ValueError:
            # A stamp that exists but won't parse is a fault, not an
            # absence (#161: a plain-text stamp fell through to "unknown"
            # silently and the doctor printed it without flagging).
            return {"kit_commit": None, "head": None, "repo": None,
                    "source": ".kit-build stamp unreadable (not JSON)",
                    "stamp_unreadable": True}
    src = read_source()
    if src and src.get("kit_commit"):
        return {"kit_commit": src["kit_commit"], "head": src.get("head"), "repo": None,
                "source": ".kit-source (copy identity; no checkout, no .kit-build stamp)"}
    return {"kit_commit": None, "head": None, "repo": None, "source": "unknown (no checkout, no .kit-build stamp)"}


def write_stamp(kit_commit=None, head=None, repo=None):
    """Write the .kit-build stamp as JSON (`kit stamp`). Values default
    from the reachable checkout; a mirror sync passes the commits it
    copied from. Nobody should write this file by hand (#161)."""
    repo = repo or find_repo()
    if repo:
        if not kit_commit:
            rel = os.path.relpath(record.KIT_ROOT.resolve(), Path(repo).resolve())
            if not rel.startswith(".."):
                _, kit_commit = _git(repo, "log", "-1", "--format=%h", "--", rel)
            else:
                # The copy lives outside the repo (a mirror): its
                # commit is the repo's own captains-kit commit —
                # --repo exists for external copies, and deriving
                # from the outside path skipped the lookup entirely,
                # so the stamp raised "no kit commit known".
                _, kit_commit = _git(repo, "log", "-1", "--format=%h", "--", "captains-kit")
        if not head:
            _, head = _git(repo, "rev-parse", "--short", "HEAD")
        # A stamp run with a checkout in reach also refreshes the
        # .kit-source identity, so any copy made from this kit from
        # now on carries its build with it (#233).
        write_source(kit_commit=kit_commit, head=head, repo=repo)
    if not kit_commit:
        src = read_source()
        if src and src.get("kit_commit"):
            kit_commit, head = src["kit_commit"], head or src.get("head")
    if not kit_commit:
        raise RuntimeError("no kit commit known — pass --kit-commit, or run inside a checkout of the repo the kit came from")
    data = {"kit_commit": kit_commit, "head": head or None}
    (record.KIT_ROOT / ".kit-build").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    return data


def check(repo=None):
    repo = repo or find_repo()
    if not repo:
        src = read_source()
        if src and src.get("data_manifest"):
            results = []
            for rel, want in sorted(src["data_manifest"].items()):
                p = record.KIT_ROOT / rel
                got = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
                results.append({"data_file": p.name, "path": rel, "file_commit": src.get("kit_commit"),
                                "latest": None, "state": "fresh" if got == want else "stale",
                                "basis": ".kit-source manifest"})
            stale = [r for r in results if r["state"] == "stale"]
            return {"repo": ".kit-source manifest (no checkout)",
                    "status": "fail" if stale else "pass", "results": results,
                    "stale": stale, "other": [],
                    "detail": ("no repo checkout reachable; the copy's data files were verified "
                               "byte-for-byte against its .kit-source manifest — integrity against "
                               "the build it names, not currency against the repo (that needs a checkout)")}
        return {"repo": None, "status": "warn", "results": [],
                "detail": "no repo checkout reachable; data freshness not checked (set CKIT_REPO to a fifteen-minute-ride checkout)"}
    seen, results = set(), []
    for fname, s in sources():
        # The key carries the phrase (or lines): two citations of the
        # same file at the same commit with different phrases are
        # different citations, and both get checked (#214 — record.json
        # cites WISDOMS.md and archive-grade twice each this way, and
        # the second phrase of each pair went unchecked).
        key = (fname, s["path"], s["file_commit"], s.get("phrase") or s.get("lines") or "")
        if key in seen:
            continue
        seen.add(key)
        rc, latest = _git(repo, "log", "-1", "--format=%h", "--", s["path"])
        cap = s["file_commit"]
        phrase = s.get("phrase")
        if phrase:
            fp = Path(repo) / s["path"]
            if fp.is_file():
                present = phrase in fp.read_text(encoding="utf-8", errors="replace")
                results.append({"data_file": fname, "path": s["path"], "file_commit": cap,
                                "latest": latest or None,
                                "state": "fresh" if present else "stale",
                                "phrase": phrase, "phrase_found": present})
                continue
        if rc != 0 or not latest:
            state = "unknown"
        elif latest.startswith(cap) or cap.startswith(latest):
            state = "fresh"
        elif _touches(repo, latest, fname):
            state = "fresh"  # the source and the kit data changed in the same commit (same-diff refresh)
        elif _git(repo, "cat-file", "-e", f"{cap}^{{commit}}")[0] != 0:
            state = "unknown"
        elif _is_ancestor(repo, cap, latest):
            state = "stale"
        elif _is_ancestor(repo, latest, cap):
            state = "behind"
        else:
            state = "unknown"
        results.append({"data_file": fname, "path": s["path"], "file_commit": cap, "latest": latest or None, "state": state})
    stale = [r for r in results if r["state"] == "stale"]
    odd = [r for r in results if r["state"] in ("behind", "unknown")]
    status = "fail" if stale else ("warn" if odd else "pass")
    return {"repo": str(repo), "status": status, "results": results,
            "stale": stale, "other": odd}


def accept(paths, repo=None):
    """Maintainers: after re-verifying a figure against its changed source, bump file_commit to the latest.

    Only the named source paths are touched. This never changes a rate or an n: re-read the source
    diff (`git diff <file_commit>..<latest> -- <path>`) and edit the figure first if it moved.
    """
    repo = repo or find_repo()
    if not repo:
        raise RuntimeError("no repo checkout reachable (set CKIT_REPO)")
    _, head = _git(repo, "rev-parse", "--short", "HEAD")
    changed = []
    for p in sorted(record.DATA_DIR.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        hit = False
        blocks = list(d.get("source") or [])
        for it in d.get("items", []):
            blocks += it.get("source", [])
        for s in blocks:
            if s["path"] in paths:
                _, latest = _git(repo, "log", "-1", "--format=%h", "--", s["path"])
                if latest and latest != s["file_commit"]:
                    changed.append({"data_file": p.name, "path": s["path"], "from": s["file_commit"], "to": latest})
                    s["file_commit"], s["main_commit"] = latest, head
                    hit = True
        if hit:
            p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return changed
