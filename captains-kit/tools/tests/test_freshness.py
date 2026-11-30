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


def _data(data, commit, path="research/table.md"):
    (data / "t.json").write_text(json.dumps({"source": [{"path": path, "file_commit": commit, "main_commit": commit}]}))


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
    """In-repo guard: a source-table PR that doesn't refresh core/data fails here."""
    if freshness.find_repo() is None:
        pytest.skip("not inside a git checkout")
    c = freshness.check()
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
