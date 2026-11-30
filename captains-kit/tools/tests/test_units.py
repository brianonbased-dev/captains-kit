"""Fault tests for the multiple<->cents translator (units.py).

The fault this tool exists to kill: an agent reading a human's
payout multiples backwards — 'bought at 9x, jumped to 4x'
taken as a loss when the contract gained (Harbor, 2026-11-24).
The direction must come out of the tool, computed, in words.
"""
import pytest

from captains_kit import api, units


def test_exact_relations():
    assert units.from_multiple(4)["price_cents"] == 25.0
    assert units.from_multiple(9)["price_cents"] == pytest.approx(11.1111, abs=1e-3)
    assert units.from_cents(25)["multiple"] == 4.0
    assert units.from_cents(50)["multiple"] == 2.0


def test_roundtrip_every_whole_cent():
    for c in range(1, 100):
        m = units.from_cents(c)["multiple_display"]  # e.g. '9.1x'
        back = units.parse(m)["price_cents"]
        assert abs(back - c) <= 1.0, (c, m, back)


def test_parse_variants():
    for text in ("9x", "9 x", "9X", "at 9x"):
        assert units.parse(text)["price_cents"] == pytest.approx(11.1111, abs=1e-3), text
    for text in ("11c", "11¢", "11 cents", "11 cent"):
        assert units.parse(text)["multiple"] == pytest.approx(100 / 11, abs=1e-3), text
    assert units.parse("$0.11")["price_cents"] == pytest.approx(11.0)
    assert units.parse("$1")["multiple"] == 1.0


def test_the_live_case_direction_is_computed():
    out = units.parse("bought up at 9x then jumped to 4x")
    assert out["direction"] == "gained"
    assert out["value_change_pct"] == pytest.approx(125.0, abs=0.6)
    assert "gained" in out["plain"]


def test_falling_contract_direction():
    out = units.parse("4x to 9x")
    assert out["direction"] == "lost"
    assert out["value_change_pct"] < 0


def test_mixed_unit_move():
    out = units.parse("11c to 4x")
    assert out["price_from_cents"] == pytest.approx(11.0)
    assert out["price_to_cents"] == 25.0
    assert out["direction"] == "gained"


def test_edges_are_flagged_not_silent():
    assert any("fee_trap" in f for f in units.from_cents(100)["flags"])
    assert any("fee_trap" in f for f in units.from_cents(99)["flags"])
    assert any("sub_cent" in f for f in units.from_multiple(200)["flags"])
    assert units.from_multiple(200)["price_cents"] == 0.5


def test_bad_inputs_say_why_and_how_to_fix():
    for bad in ("", "abc", "0x", "-3x", "150c", "0c"):
        with pytest.raises(ValueError) as e:
            units.parse(bad) if bad in ("", "abc") else units.xlate({"text": bad})
        assert str(e.value), bad


def test_registered_in_the_shared_registry():
    assert "xlate" in api.TOOLS
    out = api.call("xlate", {"text": "9x to 4x"})
    assert out["direction"] == "gained"
    assert api.call("xlate", {"multiple": 4})["price_cents"] == 25.0
    assert api.call("xlate", {"cents": 25})["multiple"] == 4.0
