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
  not_in_this_checkout
           the checkout's normalized origin is not the repo the source
           names (the public captains-kit beside private provenance
           paths, or no recognizable origin): currency is unverifiable
           here, never a fresh count and never stale
With no checkout at all, the check is a warning, not a failure.

Phrase-anchored sources (2026-11-23, #209/#199): a source may carry `phrase`, the
figure-bearing text it cites. For those, freshness is the phrase: the source is
fresh while the cited file still contains the phrase, whatever the commits did
(a header edit that shifts every line no longer stales the kit — #157/#193/#209
were all that break), and stale the moment the phrase is gone, even if the stamps
still match. `lines` is kept as a reading hint only. Sources without a phrase
keep the stamp logic above.

Shallow clones (#164): a grafted boundary commit diffs against the
empty tree, so `git log -1 -- <path>` names it for every file and
`git show --name-only` lists every file — in a --depth 1 clone the
same-diff check read that boundary as a kit refresh and passed
genuinely stale data. History a shallow clone truncated proves
nothing: a stamp source whose latest commit is a shallow boundary
(and is not the captured commit itself) is unknown, the check
WARNs, no stamp is derived from or bumped to a boundary, and the
fix is `git fetch --unshallow`. Phrase-anchored sources are
unaffected — the working tree is whole even when the history is not.
"""
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import urlparse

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


def normalize_repo(value):
    """One identity for a repo shorthand or remote URL, or None.

    `owner/repo` is the kit data's GitHub shorthand. HTTPS, SSH, git
    and scp-style remotes reduce to `host/owner/repo`, lower-cased,
    without userinfo, port, trailing slash or `.git` — so a remote's
    spelling (or any credential embedded in it) never decides or
    leaks into the comparison. Local paths and file:// remotes have
    no repo identity: a folder someone cloned from is not proof it
    is the source repo."""
    if not value:
        return None
    v = str(value).strip()
    if re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", v):
        host, path = "github.com", v
    elif "://" not in v and re.fullmatch(r"(?:[^@/]+@)?[^/:]+:.+", v):
        host, path = v.split(":", 1)
        host = host.rsplit("@", 1)[-1]
        if len(host) < 2:
            return None
    else:
        parsed = urlparse(v)
        if parsed.scheme not in ("http", "https", "ssh", "git") or not parsed.hostname:
            return None
        host, path = parsed.hostname, parsed.path
    path = path.strip("/")
    if path.lower().endswith(".git"):
        path = path[:-4].rstrip("/")
    if len([x for x in path.split("/") if x]) < 2:
        return None
    return f"{host.lower()}/{path.lower()}"


def checkout_identity(repo):
    """The checkout's normalized `origin` identity, or None when it
    has no origin or the origin is a local path."""
    rc, out = _git(repo, "remote", "get-url", "origin")
    return normalize_repo(out) if rc == 0 and out else None


def _is_ancestor(repo, a, b):
    return _git(repo, "merge-base", "--is-ancestor", a, b)[0] == 0


def _is_shallow(repo):
    return _git(repo, "rev-parse", "--is-shallow-repository")[1] == "true"


def _shallow_boundaries(repo):
    """Full SHAs of the grafted boundary commits; empty in a full clone."""
    if not _is_shallow(repo):
        return set()
    rc, p = _git(repo, "rev-parse", "--git-path", "shallow")
    if rc != 0 or not p:
        return set()
    path = Path(p)
    if not path.is_absolute():
        path = Path(repo) / path
    try:
        return {ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()}
    except OSError:
        return set()


def _is_shallow_boundary(repo, commit, boundaries=None):
    if not commit:
        return False
    if boundaries is None:
        boundaries = _shallow_boundaries(repo)
    return any(b.startswith(commit) or commit.startswith(b) for b in boundaries)


def _last_touching(repo, path):
    """`git log -1` for a path, or "" when it names only a shallow
    boundary — the boundary is named for every file, touched or not,
    so it is never a commit a stamp or a build identity may carry."""
    _, out = _git(repo, "log", "-1", "--format=%h", "--", path)
    return "" if _is_shallow_boundary(repo, out) else out


def _touches(repo, commit, data_file, boundaries=None):
    """True when `commit` also changed this kit data file (a commit can't name its own SHA).
    A shallow boundary diffs against the empty tree and lists every
    file, so it provably touches nothing (#164)."""
    if _is_shallow_boundary(repo, commit, boundaries):
        return False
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
            kit_commit = _last_touching(repo, rel if not rel.startswith("..") else "captains-kit")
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
    rel = os.path.relpath(record.KIT_ROOT.resolve(), Path(repo).resolve()) if repo else None
    shallow = _is_shallow(repo) if repo else False
    if rel and not rel.startswith(".."):  # the kit lives inside this checkout
        kit = _last_touching(repo, rel)
        _, head = _git(repo, "rev-parse", "--short", "HEAD")
        if shallow and not kit:
            return {"kit_commit": None, "head": head or None, "repo": str(repo), "shallow": True,
                    "source": "git, shallow clone (the kit's last commit is the grafted boundary, "
                              "unverified — git fetch --unshallow)"}
        return {"kit_commit": kit or None, "head": head or None, "repo": str(repo),
                "source": "git" + (" (shallow clone — boundary sources unverified; "
                                   "git fetch --unshallow)" if shallow else ""),
                "shallow": shallow}
    # The kit lives outside the reachable checkout (CKIT_REPO, or an
    # explicit repo=): the stamp stays the kit identity, but the
    # header must name the checkout freshness is judged against —
    # it used to print "no checkout" while one was in use (#164).
    ext, note = {}, ""
    if repo:
        _, repo_head = _git(repo, "rev-parse", "--short", "HEAD")
        ext = {"ckit_repo": str(repo), "ckit_repo_head": repo_head or None, "shallow": shallow}
        label = "CKIT_REPO" if os.environ.get("CKIT_REPO") else "repo"
        note = (f"; {label} checkout {repo} HEAD {repo_head or 'n/a'} (kit outside it)"
                + (" — shallow clone, stamp history truncated; git fetch --unshallow" if shallow else ""))
    stamp = record.KIT_ROOT / ".kit-build"
    if stamp.exists():
        try:
            d = json.loads(stamp.read_text(encoding="utf-8"))
            if not isinstance(d, dict):
                raise ValueError("stamp is not a JSON object")
            d["source"] = ".kit-build stamp" + (note or " (no checkout)")
            d.update(ext)
            return d
        except ValueError:
            # A stamp that exists but won't parse is a fault, not an
            # absence (#161: a plain-text stamp fell through to "unknown"
            # silently and the doctor printed it without flagging).
            return {"kit_commit": None, "head": None, "repo": None,
                    "source": ".kit-build stamp unreadable (not JSON)" + note,
                    "stamp_unreadable": True, **ext}
    src = read_source()
    if src and src.get("kit_commit"):
        return {"kit_commit": src["kit_commit"], "head": src.get("head"), "repo": None,
                "source": ".kit-source (copy identity; no .kit-build stamp)" + (note or "; no checkout"),
                **ext}
    return {"kit_commit": None, "head": None, "repo": None,
            "source": "unknown (no .kit-build stamp)" + (note or "; no checkout"), **ext}


def write_stamp(kit_commit=None, head=None, repo=None):
    """Write the .kit-build stamp as JSON (`kit stamp`). Values default
    from the reachable checkout; a mirror sync passes the commits it
    copied from. Nobody should write this file by hand (#161)."""
    repo = repo or find_repo()
    if repo:
        if not kit_commit:
            rel = os.path.relpath(record.KIT_ROOT.resolve(), Path(repo).resolve())
            if not rel.startswith(".."):
                kit_commit = _last_touching(repo, rel)
            else:
                # The copy lives outside the repo (a mirror): its
                # commit is the repo's own captains-kit commit —
                # --repo exists for external copies, and deriving
                # from the outside path skipped the lookup entirely,
                # so the stamp raised "no kit commit known".
                kit_commit = _last_touching(repo, "captains-kit")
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


def _manifest_check():
    src = read_source()
    if not src or not src.get("data_manifest"):
        return {"state": "absent", "mismatches": []}
    mismatches = []
    for rel, want in sorted(src["data_manifest"].items()):
        p = record.KIT_ROOT / rel
        got = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
        if got != want:
            mismatches.append(rel)
    return {"state": "mismatch" if mismatches else "verified",
            "mismatches": mismatches, "kit_commit": src.get("kit_commit")}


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
                "detail": "no repo checkout reachable; data freshness not checked (set CKIT_REPO to a current full checkout of the repo you cloned this kit from — the public captains-kit for outsiders)"}
    shallow = _is_shallow(repo)
    boundaries = _shallow_boundaries(repo) if shallow else set()
    identity = checkout_identity(repo)
    all_sources = sources()
    source_repos = sorted({normalize_repo(s["repo"]) or str(s["repo"])
                           for _f, s in all_sources if s.get("repo")})
    seen, results = set(), []
    for fname, s in all_sources:
        # The key carries the phrase (or lines): two citations of the
        # same file at the same commit with different phrases are
        # different citations, and both get checked (#214 — record.json
        # cites WISDOMS.md and archive-grade twice each this way, and
        # the second phrase of each pair went unchecked).
        key = (fname, s["path"], s["file_commit"], s.get("phrase") or s.get("lines") or "")
        if key in seen:
            continue
        seen.add(key)
        if s.get("repo") and (normalize_repo(s["repo"]) is None
                              or normalize_repo(s["repo"]) != identity):
            # Identity first, paths second: a same-named path in another
            # repo proves nothing, and a private path absent from the
            # public edition is absent by design, not stale data.
            # (A source with no repo field keeps the legacy local check.)
            results.append({"data_file": fname, "path": s["path"],
                            "file_commit": s["file_commit"], "latest": None,
                            "state": "not_in_this_checkout",
                            "source_repo": normalize_repo(s["repo"]) or str(s["repo"])})
            continue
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
        boundary = False
        if rc != 0 or not latest:
            state = "unknown"
        elif latest.startswith(cap) or cap.startswith(latest):
            # Even at a boundary: no retained commit after the capture
            # touched the file, so the capture still stands.
            state = "fresh"
        elif _is_shallow_boundary(repo, latest, boundaries):
            # Truncated history names the boundary for every file;
            # whether the source moved after the capture is exactly
            # what this clone cannot say (#164). Unknown, never fresh.
            state, boundary = "unknown", True
        elif _touches(repo, latest, fname, boundaries):
            state = "fresh"  # the source and the kit data changed in the same commit (same-diff refresh)
        elif _git(repo, "cat-file", "-e", f"{cap}^{{commit}}")[0] != 0:
            state = "unknown"
        elif _is_ancestor(repo, cap, latest):
            state = "stale"
        elif _is_ancestor(repo, latest, cap):
            state = "behind"
        else:
            state = "unknown"
        row = {"data_file": fname, "path": s["path"], "file_commit": cap,
               "latest": latest or None, "state": state}
        if boundary:
            row["shallow_boundary"] = True
        results.append(row)
    stale = [r for r in results if r["state"] == "stale"]
    odd = [r for r in results if r["state"] in ("behind", "unknown", "not_in_this_checkout")]
    if results and all(r["state"] == "not_in_this_checkout" for r in results):
        # No source can be judged in this checkout. repo=None is the
        # doctor's existing detail-carrying WARN path: it prints this
        # detail instead of a fresh count, so doctor.py needs no edit
        # and an outsider never sees private paths framed as 0/N fresh.
        label = ("private source repo" if source_repos ==
                 ["github.com/brianonbased-dev/fifteen-minute-ride"] else "source repo")
        manifest = _manifest_check()
        if manifest["state"] == "verified":
            manifest_text = ("The .kit-source manifest verified byte-for-byte — "
                             "integrity against the build it names, not currency.")
        elif manifest["state"] == "mismatch":
            manifest_text = (".kit-source manifest mismatch: "
                             + ", ".join(manifest["mismatches"])
                             + " — the data files are not the ones that build shipped.")
        else:
            manifest_text = ("No .kit-source manifest is present in this copy, so "
                             "this check does not verify manifest integrity either.")
        who = (f"checkout identity {identity} does not match the {label} "
               f"{', '.join(source_repos)} named by the kit data" if identity else
               f"this checkout has no recognizable origin identity, so it cannot "
               f"be matched to the {label} {', '.join(source_repos)} named by the kit data")
        return {"repo": None, "checkout": str(repo),
                "checkout_identity": identity, "source_repos": source_repos,
                "status": "fail" if manifest["state"] == "mismatch" else "warn",
                "results": results, "stale": [], "other": results,
                "shallow": shallow, "manifest": manifest,
                "detail": (who + "; the provenance paths are not in this checkout, "
                           "so data currency is unverifiable here (not stale, not "
                           "fresh). " + manifest_text + " Pointing CKIT_REPO at "
                           "this or another public checkout cannot clear this; "
                           "only a checkout of the source repo, if you already "
                           "have access, can check currency.")}
    status = "fail" if stale else ("warn" if odd else "pass")
    out = {"repo": str(repo), "checkout_identity": identity,
           "source_repos": source_repos, "status": status, "results": results,
           "stale": stale, "other": odd, "shallow": shallow}
    details = []
    if any(r["state"] == "not_in_this_checkout" for r in results):
        details.append("sources naming another repo are not_in_this_checkout: "
                       "their currency is unverifiable here")
    if shallow:
        details.append("shallow clone: stamp sources at the grafted boundary are unknown, "
                       "not fresh — run `git fetch --unshallow` (or clone in full) so "
                       "freshness can be checked")
    if details:
        out["detail"] = "; ".join(details)
    return out


def accept(paths, repo=None):
    """Maintainers: after re-verifying a figure against its changed source, bump file_commit to the latest.

    Only the named source paths are touched. This never changes a rate or an n: re-read the source
    diff (`git diff <file_commit>..<latest> -- <path>`) and edit the figure first if it moved.
    """
    repo = repo or find_repo()
    if not repo:
        raise RuntimeError("no repo checkout reachable (set CKIT_REPO)")
    if _is_shallow(repo):
        raise RuntimeError("shallow clone: `git log -1` names the grafted boundary for every "
                           "file, so no file_commit may be bumped from it — git fetch --unshallow first")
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
