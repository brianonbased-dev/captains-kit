"""The fork verdict and the append lock (coach's audit, 2026-12-06).

Dogfood Captain's logbook carried two rows with the same seq and the
same prev_hash, written 0.2 ms apart by two writers racing the
read-tail -> append path: a concurrent-append FORK. verify_chain read
it as a generic break, indistinguishable from tampering. These tests
pin the two fixes: the verifier names a fork as a fork, and _write
serializes writers so a fork cannot form.
"""
import json
import threading
import time
from pathlib import Path

import pytest

from captains_kit import logbook

CLOSE = "2026-12-01T17:15:00Z"


@pytest.fixture
def lb(tmp_path, monkeypatch):
    monkeypatch.setenv("CKIT_FAKE_NOW", "2026-12-01T17:08:00Z")
    return str(tmp_path / "lb")


def _note(text):
    return {"type": "note", "text": text}


def _raw_append(d, entry):
    with open(logbook._file(d), "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def _fork_pair(lb):
    """Append two rows computed off the same tail, as the race wrote them."""
    d = logbook.logbook_dir(lb)
    rows = logbook._entries(d)
    tail_hash = rows[-1]["hash"]
    seq = len(rows) + 1
    pair = []
    for door in (200, 422):
        e = {"type": "note", "text": f"marker-game open note (door={door})",
             "seq": seq, "written_at": "2026-12-07T05:15:20Z",
             "prev_hash": tail_hash}
        e["hash"] = logbook._hash(e)
        _raw_append(d, e)
        pair.append(e)
    return pair


def test_fork_is_named_a_fork_not_a_break(lb):
    logbook.append(_note("one"), lb)
    logbook.append(_note("two"), lb)
    _fork_pair(lb)
    st = logbook.chain_status(logbook.logbook_dir(lb))
    assert st["status"] == "fork"
    assert st["fork_rows"] == [3, 4]  # the two rows sharing seq 3
    assert st["at_seq"] == 3
    ok, bad = logbook.verify_chain(logbook.logbook_dir(lb))
    assert ok is False and bad == 4  # the failure surfaces at the second fork row
    s = logbook.read(lb)["summary"]
    assert s["chain_ok"] is False and s["chain_status"] == "fork"
    assert s["chain_fork_rows"] == [3, 4]


def test_tampered_row_is_a_break_not_a_fork(lb):
    logbook.append(_note("one"), lb)
    logbook.append(_note("two"), lb)
    d = logbook.logbook_dir(lb)
    rows = logbook._entries(d)
    rows[1]["text"] = "edited by hand"
    logbook._file(d).write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
        encoding="utf-8")
    st = logbook.chain_status(d)
    assert st["status"] == "break"
    assert logbook.read(lb)["summary"]["chain_status"] == "break"


def test_clean_chain_reports_ok(lb):
    logbook.append(_note("one"), lb)
    st = logbook.chain_status(logbook.logbook_dir(lb))
    assert st["status"] == "ok" and st["at_seq"] is None
    assert logbook.read(lb)["summary"]["chain_status"] == "ok"


def test_concurrent_writes_serialize_into_one_chain(lb, monkeypatch):
    real_entries = logbook._entries

    def slow_entries(d):
        rows = real_entries(d)
        time.sleep(0.05)  # widen the read-tail -> append race window
        return rows

    monkeypatch.setattr(logbook, "_entries", slow_entries)
    errors = []

    def writer(tag):
        try:
            for i in range(5):
                logbook.append(_note(f"{tag}-{i}"), lb)
        except Exception as e:  # noqa: BLE001 - collected and asserted below
            errors.append(e)

    threads = [threading.Thread(target=writer, args=(t,)) for t in ("a", "b")]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert not errors
    d = logbook.logbook_dir(lb)
    rows = logbook._entries(d)
    assert len(rows) == 10
    assert sorted(r["seq"] for r in rows) == list(range(1, 11))
    ok, bad = logbook.verify_chain(d)
    assert ok is True and bad is None
    assert not Path(d, "logbook.lock").exists()  # the lock is released
