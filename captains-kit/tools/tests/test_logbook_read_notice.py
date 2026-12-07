"""logbook-read API carries the #913 notice and 4.41 legend (docs PR follow-up)."""
from captains_kit import api, legal_copy, logbook


def test_logbook_read_notice_is_fixed_and_does_not_rewrite_the_book(tmp_path):
    lb = str(tmp_path)
    raw = logbook.read(lb)
    out = api.call("logbook_read", {"logbook_dir": lb, "last": 50})
    assert out["notice"] == legal_copy.NOTICE
    assert legal_copy.HUMAN_NOTE in out["notice"]
    assert legal_copy.CFTC_441_LEGEND in out["notice"]
    assert "notice" not in raw
    assert out["summary"] == raw["summary"]
    assert out["entries"] == raw["entries"]
