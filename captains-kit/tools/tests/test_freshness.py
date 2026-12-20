import hashlib
import json
import subprocess

import pytest
from captains_kit import doctor, freshness, record


def _git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def repo(tmp_path, monkeypatch):
    r = tmp_path / "repo"
    (r / "research").mkdir(parents=True)
    _git(tmp_path, "init", "-q", str(r))
    _git(r, "config", "user.email", "t@t"); _git(r, "config", "user.name", "t")
    f = r / "research" / "table.md"
    f.write_text("v1\n"); _git(r, "add", "-A"); _git(r, "commit", "-qm", "v1")
    old = _git(r, "log", "-1", "--format=%h")
    f.write_text("v2\n"); _git(r, "commit", "-qam", "v2")
    new = _git(r, "log", "-1", "--format=%h")
    data = tmp_path / "data"; data.mkdir()
    monkeypatch.setattr(record, "DATA_DIR", data)
    monkeypatch.setenv("CKIT_REPO", str(r))
    return r, data, old, new


def _data(data, commit, path="research/table.md", repo=None):
    source = {"path": path, "file_commit": commit, "main_commit": commit}
    if repo:
        source["repo"] = repo
    (data / "t.json").write_text(json.dumps({"source": [source]}))


def test_fresh_when_file_commit_is_latest(repo):
    r, data, old, new = repo
    _data(data, new)
    c = freshness.check()
    assert c["status"] == "pass" and c["results"][0]["state"] == "fresh"


def test_stale_when_source_changed_after_capture(repo):
    r, data, old, new = repo
    _data(data, old)
    c = freshness.check()
    assert c["status"] == "fail" and c["stale"][0]["latest"] == new


def test_unknown_commit_or_missing_path_warns(repo):
    r, data, old, new = repo
    _data(data, "deadbee")
    assert freshness.check()["status"] == "warn"
    _data(data, new, path="research/gone.md")
    assert freshness.check()["results"][0]["state"] == "unknown"


def test_behind_when_checkout_older_than_capture(repo):
    r, data, old, new = repo
    _data(data, new)
    _git(r, "checkout", "-q", old)
    c = freshness.check()
    assert c["status"] == "warn" and c["results"][0]["state"] == "behind"


def test_no_checkout_is_a_warning(tmp_path, monkeypatch):
    monkeypatch.setenv("CKIT_REPO", str(tmp_path / "nope"))
    # Isolated from the real kit folder: a copy stamped by `kit stamp`
    # (the sanctioned post-copy step) carries .kit-source, which turns
    # this path into the manifest check and failed this test (2026-12-17).
    monkeypatch.setattr(freshness, "_source_file", lambda: tmp_path / "absent.kit-source")
    c = freshness.check()
    assert c["repo"] is None and c["status"] == "warn"


def test_accept_bumps_only_named_paths(repo):
    r, data, old, new = repo
    _data(data, old)
    ch = freshness.accept({"research/table.md"})
    assert ch and ch[0]["to"] == new
    assert freshness.check()["status"] == "pass"


def _step7(monkeypatch, result, tmp_path):
    monkeypatch.setattr(freshness, "check", lambda repo=None: result)
    r = doctor.run("grok-bot", str(tmp_path / "lb"), offline=True, check_server=False, loaded_token=doctor.adapter_token("grok-bot"))
    return r, r["steps"][6]


def test_doctor_step7_fails_on_stale_and_lists_it(monkeypatch, tmp_path):
    stale = {"data_file": "flip_grid.json", "path": "research/flip-table.md", "file_commit": "e8757d1", "latest": "5aea042", "state": "stale"}
    r, s = _step7(monkeypatch, {"repo": "/r", "status": "fail", "results": [stale], "stale": [stale], "other": []}, tmp_path)
    assert s["status"] == "FAIL" and "research/flip-table.md" in s["detail"] and "refresh-data" in s["fix"]
    assert 7 in r["failed_steps"]


def test_doctor_step7_warns_without_checkout(monkeypatch, tmp_path):
    r, s = _step7(monkeypatch, {"repo": None, "status": "warn", "results": [], "detail": "no repo checkout reachable"}, tmp_path)
    assert s["status"] == "WARN" and 7 not in r["failed_steps"] and 7 in r["warn_steps"] and "CKIT_REPO" in s["fix"]


def test_doctor_header_prints_kit_build():
    r = doctor.run("grok-bot", None, offline=True, check_server=False)
    assert "kit build:" in doctor.render(r).splitlines()[0]


def test_shipped_data_is_fresh_against_this_checkout():
    """In-repo guard: a source-table PR that doesn't refresh core/data
    fails here. It asserts a pass only when this checkout's normalized
    origin is exactly the source repo every shipped source names; a
    public or other checkout cannot contain the private provenance
    paths, so its honest result is the identity WARN tested below,
    never a fresh-count failure."""
    repo = freshness.find_repo()
    if repo is None:
        pytest.skip("not inside a git checkout")
    declared = {freshness.normalize_repo(s["repo"])
                for _fname, s in freshness.sources() if s.get("repo")}
    identity = freshness.checkout_identity(repo)
    c = freshness.check()
    if declared != {identity}:
        # Another checkout (the public captains-kit): currency is
        # unverifiable here by design, so this used to skip — a pass by
        # skip. Integrity is checkable: every source must read
        # not_in_this_checkout and the copy's .kit-source manifest must
        # verify byte-for-byte. A public edition shipped without the
        # manifest, or with data that differs from the build it names,
        # fails here. (2026-12-17, independent auditor lane - Claude (Anthropic).)
        results = c.get("results") or []
        assert results and all(r["state"] == "not_in_this_checkout" for r in results), (
            f"checkout identity {identity!r} is not the sources' repo "
            f"{sorted(x for x in declared if x)!r}, yet some source was judged here: "
            f"{[r for r in results if r['state'] != 'not_in_this_checkout'][:3]}")
        m = c.get("manifest") or {}
        assert m.get("state") == "verified", (
            "kit copy outside its source repo must prove integrity: .kit-source manifest "
            f"state {m.get('state')!r}, mismatches {m.get('mismatches')}")
        return
    assert c["status"] == "pass", c.get("stale") or c.get("other")


def test_same_commit_refresh_counts_as_fresh(tmp_path, monkeypatch):
    r = tmp_path / "repo"
    (r / "research").mkdir(parents=True); (r / "kit" / "data").mkdir(parents=True)
    _git(tmp_path, "init", "-q", str(r)); _git(r, "config", "user.email", "t@t"); _git(r, "config", "user.name", "t")
    (r / "research" / "table.md").write_text("v1\n"); _git(r, "add", "-A"); _git(r, "commit", "-qm", "v1")
    old = _git(r, "log", "-1", "--format=%h")
    monkeypatch.setattr(record, "DATA_DIR", r / "kit" / "data"); monkeypatch.setenv("CKIT_REPO", str(r))
    (r / "research" / "table.md").write_text("v2\n")
    _data(r / "kit" / "data", old)  # data refreshed in the same commit, still naming the previous SHA
    _git(r, "add", "-A"); _git(r, "commit", "-qm", "v2 + kit refresh")
    assert freshness.check()["results"][0]["state"] == "fresh"


def test_kit_build_falls_back_when_repo_does_not_contain_the_kit(repo):
    r, data, old, new = repo  # CKIT_REPO points at a checkout that does not hold the kit
    b = freshness.kit_build()
    assert b["source"] != "git"


@pytest.fixture
def phrase_repo(tmp_path, monkeypatch):
    """A guide-like cited file plus a kit data file citing it by phrase."""
    r = tmp_path / "repo"
    r.mkdir(parents=True)
    _git(tmp_path, "init", "-q", str(r))
    _git(r, "config", "user.email", "t@t"); _git(r, "config", "user.name", "t")
    g = r / "guide.md"
    g.write_text("header one\nheader two\nLEADS held 86% (526 posts across 237 rounds)\n")
    _git(r, "add", "-A"); _git(r, "commit", "-qm", "guide v1")
    cap = _git(r, "log", "-1", "--format=%h")
    data = tmp_path / "data"; data.mkdir()
    (data / "t.json").write_text(json.dumps({"source": [{
        "path": "guide.md", "file_commit": cap, "main_commit": cap,
        "lines": "3", "phrase": "LEADS held 86% (526 posts across 237 rounds)"}]}))
    monkeypatch.setattr(record, "DATA_DIR", data)
    monkeypatch.setenv("CKIT_REPO", str(r))
    return r, g


def test_phrase_survives_a_header_shift(phrase_repo):
    # The #157/#193/#209 break: a re-issue grows the header, every
    # line moves, the figure doesn't. Stamp logic alone would call
    # this stale; the phrase anchor must not.
    r, g = phrase_repo
    g.write_text("brand\nnew\nheader\nlines\nhere\n" + g.read_text())
    _git(r, "commit", "-qam", "guide re-issue: header grew")
    c = freshness.check()
    assert c["results"][0]["state"] == "fresh" and c["results"][0]["phrase_found"] is True
    assert c["status"] == "pass"


def test_phrase_fails_when_the_figure_moves(phrase_repo):
    r, g = phrase_repo
    g.write_text(g.read_text().replace("86%", "85%"))
    _git(r, "commit", "-qam", "figure changed")
    c = freshness.check()
    assert c["results"][0]["state"] == "stale" and c["results"][0]["phrase_found"] is False
    assert c["status"] == "fail"


def _bare_kit(tmp_path, monkeypatch, stamp_text=None):
    kit = tmp_path / "kit"; kit.mkdir(exist_ok=True)
    if stamp_text is not None:
        (kit / ".kit-build").write_text(stamp_text)
    monkeypatch.setattr(record, "KIT_ROOT", kit)
    monkeypatch.delenv("CKIT_REPO", raising=False)
    return kit


def test_kit_build_unreadable_stamp_is_flagged(tmp_path, monkeypatch):
    # #161: a plain-text stamp fell through to "unknown" silently.
    _bare_kit(tmp_path, monkeypatch, "kit is at 87aae77\n")
    b = freshness.kit_build()
    assert b["stamp_unreadable"] is True and "unreadable" in b["source"]
    # Valid JSON, wrong shape (a bare string) is unreadable too.
    _bare_kit(tmp_path, monkeypatch, '"87aae77"')
    assert freshness.kit_build()["stamp_unreadable"] is True


def test_write_stamp_round_trips(tmp_path, monkeypatch):
    kit = _bare_kit(tmp_path, monkeypatch)
    freshness.write_stamp(kit_commit="1c6130f", head="87aae77")
    json.loads((kit / ".kit-build").read_text())  # parses as JSON
    b = freshness.kit_build()
    assert b["kit_commit"] == "1c6130f" and b["head"] == "87aae77"
    assert not b.get("stamp_unreadable")


def test_doctor_step7_warns_on_unreadable_stamp(monkeypatch, tmp_path):
    monkeypatch.setattr(freshness, "check", lambda repo=None: {"repo": "/r", "status": "pass", "results": [], "stale": [], "other": []})
    monkeypatch.setattr(freshness, "kit_build", lambda repo=None: {"kit_commit": None, "head": None, "repo": None,
                        "source": ".kit-build stamp unreadable (not JSON)", "stamp_unreadable": True})
    tok = doctor.adapter_token("grok-bot")
    r = doctor.run("grok-bot", str(tmp_path / "lb"), offline=True, check_server=False, loaded_token=tok)
    s = r["steps"][6]
    assert s["status"] == "WARN" and 7 in r["warn_steps"] and "kit stamp" in s["fix"]


def test_check_checks_every_phrase_on_a_shared_commit(tmp_path, monkeypatch):
    # #214: two citations of one file at one commit, different phrases.
    # The second phrase is missing from the file — the audit must see
    # both citations and fail on the missing one.
    r = tmp_path / "repo"
    r.mkdir(parents=True)
    _git(tmp_path, "init", "-q", str(r))
    _git(r, "config", "user.email", "t@t"); _git(r, "config", "user.name", "t")
    g = r / "guide.md"
    g.write_text("first figure 86% held\n")
    _git(r, "add", "-A"); _git(r, "commit", "-qm", "guide")
    cap = _git(r, "log", "-1", "--format=%h")
    data = tmp_path / "data"; data.mkdir()
    (data / "t.json").write_text(json.dumps({"source": [
        {"path": "guide.md", "file_commit": cap, "main_commit": cap, "lines": "1", "phrase": "first figure 86% held"},
        {"path": "guide.md", "file_commit": cap, "main_commit": cap, "lines": "9", "phrase": "second figure 93% held"}]}))
    monkeypatch.setattr(record, "DATA_DIR", data)
    monkeypatch.setenv("CKIT_REPO", str(r))
    c = freshness.check()
    assert len(c["results"]) == 2
    assert c["status"] == "fail" and len(c["stale"]) == 1
    assert c["stale"][0]["phrase"] == "second figure 93% held"


def test_write_stamp_derives_head_from_repo(repo, tmp_path, monkeypatch):
    r, data, old, new = repo
    kit = tmp_path / "kit"; kit.mkdir()
    monkeypatch.setattr(record, "KIT_ROOT", kit)
    freshness.write_stamp(kit_commit="abc1234", repo=str(r))
    b = freshness.kit_build()
    assert b["kit_commit"] == "abc1234" and b["head"] == new


def test_write_stamp_external_copy_repo_only(tmp_path, monkeypatch):
    # #218: a kit copy OUTSIDE the repo, stamped with only repo= —
    # kit_commit derives from the repo's captains-kit history, head
    # from the repo HEAD.
    r = tmp_path / "repo"
    (r / "captains-kit").mkdir(parents=True)
    _git(tmp_path, "init", "-q", str(r))
    _git(r, "config", "user.email", "t@t"); _git(r, "config", "user.name", "t")
    (r / "captains-kit" / "x.txt").write_text("kit v1\n")
    _git(r, "add", "-A"); _git(r, "commit", "-qm", "kit v1")
    kit_sha = _git(r, "log", "-1", "--format=%h")
    (r / "other.txt").write_text("elsewhere\n")
    _git(r, "add", "-A"); _git(r, "commit", "-qm", "other work")
    head_sha = _git(r, "log", "-1", "--format=%h")
    assert kit_sha != head_sha
    outside = tmp_path / "mirror-kit"; outside.mkdir()
    monkeypatch.setattr(record, "KIT_ROOT", outside)
    freshness.write_stamp(repo=str(r))
    b = freshness.kit_build()
    assert b["kit_commit"] == kit_sha and b["head"] == head_sha


def _depth1_stale_clone(tmp_path):
    """#164 fault by construction: a genuinely stale stamp source
    inside a --depth 1 clone. The source table moves AFTER the kit
    data captured it (stale in a full clone), and that moving commit
    is HEAD. In the shallow clone HEAD is the grafted boundary: it
    diffs against the empty tree, so `git log -1 -- <path>` names it
    for every file and `git show --name-only` lists every file —
    the same-diff _touches check then reads the boundary as a kit
    refresh and passes stale data. A phrase-anchored source rides
    along: its figure is still in the working tree, which a shallow
    clone does prove, so it must stay fresh."""
    src = tmp_path / "src"
    (src / "research").mkdir(parents=True)
    (src / "captains-kit" / "core" / "data").mkdir(parents=True)
    _git(tmp_path, "init", "-q", str(src))
    _git(src, "config", "user.email", "t@t"); _git(src, "config", "user.name", "t")
    (src / "research" / "table.md").write_text("figure v1\n")
    (src / "research" / "guide.md").write_text("LEADS held 86% (526 posts)\n")
    _git(src, "add", "-A"); _git(src, "commit", "-qm", "sources v1")
    cap = _git(src, "log", "-1", "--format=%h")
    data = src / "captains-kit" / "core" / "data"
    _data(data, cap)
    (data / "p.json").write_text(json.dumps({"source": [{
        "path": "research/guide.md", "file_commit": cap, "main_commit": cap,
        "phrase": "LEADS held 86% (526 posts)"}]}))
    _git(src, "add", "-A"); _git(src, "commit", "-qm", "kit captures v1")
    (src / "research" / "table.md").write_text("figure v2 — moved, kit not refreshed\n")
    _git(src, "commit", "-qam", "source moves; kit stale")
    head = _git(src, "log", "-1", "--format=%h")
    shallow = tmp_path / "shallow"
    # --depth is ignored for a plain local path; file:// forces the transport.
    _git(tmp_path, "clone", "-q", "--depth", "1", src.as_uri(), str(shallow))
    assert _git(shallow, "rev-parse", "--is-shallow-repository") == "true"
    return shallow, cap, head


def test_depth1_clone_warns_unknown_never_passes_stale(tmp_path, monkeypatch):
    shallow, cap, head = _depth1_stale_clone(tmp_path)
    real_data = record.DATA_DIR
    monkeypatch.setattr(record, "DATA_DIR", shallow / "captains-kit" / "core" / "data")
    monkeypatch.setenv("CKIT_REPO", str(shallow))
    c = freshness.check()
    by_file = {r["data_file"]: r for r in c["results"]}
    assert c["status"] == "warn" and c["shallow"] is True
    assert by_file["t.json"]["state"] == "unknown"
    assert by_file["t.json"]["shallow_boundary"] is True
    assert "unshallow" in c["detail"]
    # Content is not history: the phrase is in the tree, so it stays fresh.
    assert by_file["p.json"]["state"] == "fresh"
    # The boundary commit touches nothing provably: it diffs against empty.
    assert freshness._touches(shallow, head, "t.json") is False
    # And the stamp must not be bumped from truncated history either.
    with pytest.raises(RuntimeError, match="shallow"):
        freshness.accept({"research/table.md"})
    # Doctor step 7 surfaces the same verdict as WARN, never PASS.
    monkeypatch.setattr(record, "DATA_DIR", real_data)
    r, s = _step7(monkeypatch, c, tmp_path)
    assert s["status"] == "WARN" and 7 in r["warn_steps"] and 7 not in r["failed_steps"]


def test_kit_build_in_shallow_clone_names_no_boundary_commit(tmp_path, monkeypatch):
    shallow, cap, head = _depth1_stale_clone(tmp_path)
    monkeypatch.setattr(record, "KIT_ROOT", shallow / "captains-kit")
    monkeypatch.setenv("CKIT_REPO", str(shallow))
    b = freshness.kit_build()
    # `git log -1 -- captains-kit` names the grafted boundary, which
    # did not necessarily touch the kit — unknown, said plainly.
    assert b["kit_commit"] is None and b["head"] == head
    assert b["shallow"] is True and "shallow" in b["source"] and "unshallow" in b["source"]
    # Nor may a stamp be derived from that boundary commit.
    with pytest.raises(RuntimeError):
        freshness.write_stamp(repo=str(shallow))


def test_kit_build_header_names_ckit_repo_for_external_kit(repo, tmp_path, monkeypatch):
    # #164: a kit outside CKIT_REPO falls back to its stamp, and the
    # header used to hide which checkout freshness was judged against.
    r, data, old, new = repo
    kit = tmp_path / "kit"; kit.mkdir()
    (kit / ".kit-build").write_text(json.dumps({"kit_commit": "abc1234", "head": "def5678"}))
    monkeypatch.setattr(record, "KIT_ROOT", kit)
    b = freshness.kit_build()
    assert b["kit_commit"] == "abc1234"  # the stamp stays the kit identity
    assert b["ckit_repo"] == str(r) and b["ckit_repo_head"] == new
    header = doctor.render({"kit_build": b, "steps": [], "ok": True, "passed": 0,
                            "failed_steps": [], "warn_steps": []}).splitlines()[0]
    assert "CKIT_REPO" in header and str(r) in header and new in header


SOURCE_REPO = "brianonbased-dev/fifteen-minute-ride"


def test_normalize_repo_identities():
    want = "github.com/brianonbased-dev/fifteen-minute-ride"
    for value in (
        SOURCE_REPO,
        "https://github.com/BrianOnBased-Dev/Fifteen-Minute-Ride.git",
        "https://user@github.com/brianonbased-dev/fifteen-minute-ride/",
        "git@github.com:brianonbased-dev/fifteen-minute-ride.git",
        "ssh://git@github.com/brianonbased-dev/fifteen-minute-ride.git",
        "git://github.com/brianonbased-dev/fifteen-minute-ride",
    ):
        assert freshness.normalize_repo(value) == want, value
    assert freshness.normalize_repo("https://example.com/brianonbased-dev/fifteen-minute-ride") != want
    assert freshness.normalize_repo("/tmp/fifteen-minute-ride") is None
    assert freshness.normalize_repo("file:///tmp/fifteen-minute-ride") is None
    assert freshness.normalize_repo("") is None


def test_public_checkout_warns_identity_not_zero_fresh(repo, monkeypatch, tmp_path):
    # The fresh public clone: its origin is captains-kit, while every
    # shipped source names the private provenance repo. Those paths
    # are absent by design; calling that 0/N fresh reads as stale data.
    r, data, old, new = repo
    _git(r, "remote", "add", "origin", "https://github.com/brianonbased-dev/captains-kit.git")
    _data(data, new, repo=SOURCE_REPO)
    # The no-manifest case, isolated from whether the real kit folder
    # was stamped (a stamped copy failed this test, 2026-12-17).
    monkeypatch.setattr(freshness, "_source_file", lambda: tmp_path / "absent.kit-source")
    c = freshness.check()
    assert c["status"] == "warn" and c["repo"] is None
    assert c["checkout_identity"] == "github.com/brianonbased-dev/captains-kit"
    assert c["source_repos"] == ["github.com/brianonbased-dev/fifteen-minute-ride"]
    assert [x["state"] for x in c["results"]] == ["not_in_this_checkout"]
    assert "private source repo" in c["detail"]
    assert "currency is unverifiable here" in c["detail"]
    assert "No .kit-source manifest" in c["detail"]
    assert "cannot clear" in c["detail"]
    monkeypatch.setattr(record, "DATA_DIR", record.KIT_ROOT / "core" / "data")
    # Doctor needs no edit for this: repo=None is its existing
    # detail-carrying WARN path, and no fresh count is printed.
    _r, s = _step7(monkeypatch, c, tmp_path)
    assert s["status"] == "WARN" and "private source repo" in s["detail"]
    assert "sources fresh" not in s["detail"]


def test_checkout_without_origin_cannot_claim_source_identity(repo):
    r, data, old, new = repo
    _data(data, new, repo=SOURCE_REPO)
    c = freshness.check()
    assert c["status"] == "warn" and c["checkout_identity"] is None
    assert c["results"][0]["state"] == "not_in_this_checkout"
    assert "no recognizable origin identity" in c["detail"]


def test_source_checkout_identity_match_still_passes(repo):
    r, data, old, new = repo
    _git(r, "remote", "add", "origin", "git@github.com:BrianOnBased-Dev/Fifteen-Minute-Ride.git")
    _data(data, new, repo=SOURCE_REPO)
    c = freshness.check()
    assert c["status"] == "pass" and c["results"][0]["state"] == "fresh"
    assert c["checkout_identity"] == "github.com/brianonbased-dev/fifteen-minute-ride"


def test_deleted_source_in_source_repo_is_not_masked(repo):
    r, data, old, new = repo
    _git(r, "remote", "add", "origin", "https://github.com/brianonbased-dev/fifteen-minute-ride.git")
    _data(data, new, repo=SOURCE_REPO)
    _git(r, "rm", "-q", "research/table.md")
    _git(r, "commit", "-qm", "delete the cited source")
    c = freshness.check()
    assert c["status"] == "fail"
    assert c["results"][0]["state"] == "stale"
    assert c["stale"][0]["path"] == "research/table.md"


def test_foreign_checkout_manifest_is_integrity_not_currency(repo, tmp_path, monkeypatch):
    r, _data_dir, old, new = repo
    _git(r, "remote", "add", "origin", "https://github.com/brianonbased-dev/captains-kit.git")
    kit = tmp_path / "kit-copy"
    data = kit / "core" / "data"
    data.mkdir(parents=True)
    monkeypatch.setattr(record, "KIT_ROOT", kit)
    monkeypatch.setattr(record, "DATA_DIR", data)
    _data(data, new, repo=SOURCE_REPO)
    manifest = {"core/data/t.json": hashlib.sha256((data / "t.json").read_bytes()).hexdigest()}
    (kit / ".kit-source").write_text(json.dumps(
        {"repo": SOURCE_REPO, "kit_commit": new, "data_manifest": manifest}))
    c = freshness.check()
    assert c["status"] == "warn" and c["manifest"]["state"] == "verified"
    assert "integrity against the build it names, not currency" in c["detail"]
    # A changed data file is a real integrity failure, not hidden by
    # the foreign-checkout WARN.
    (data / "t.json").write_text((data / "t.json").read_text() + " ")
    c = freshness.check()
    assert c["status"] == "fail" and c["manifest"]["state"] == "mismatch"
    assert "core/data/t.json" in c["detail"]
