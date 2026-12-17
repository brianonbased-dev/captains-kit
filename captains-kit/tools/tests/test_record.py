import pytest

from captains_kit import record


def test_fee_50c_marginal_matches_guide():
    r = record.fee(50, 1)
    assert r["fee_marginal_per_contract_cents"] == 1.75
    assert r["fee_order_dollars"] == 0.02  # Kalshi rounds up per order
    assert r["all_in_cost_dollars"] == 0.53


def test_99c_trap_loses_even_when_it_wins():
    r = record.fee(99, 1)
    assert r["fee_trap"] and r["net_if_wins_dollars"] < 0 and r["break_even_exit_cents"] is None
    assert record.fee(0.995, 1)["fee_trap"]


def test_sub_cent_and_dollar_inputs():
    assert record.fee(0.5, 1) == record.fee(50, 1)
    assert record.fee(0.4, 3)["price_cents"] == 40.0
    r = record.fee(0.5, 1)  # 0.5 dollars
    assert r["price_cents"] == 50.0


def test_fee_rejects_bad_price():
    import pytest
    for bad in (0, -1, 150):
        with pytest.raises(ValueError):
            record.fee(bad, 1)
    # 100 is no longer a rejection: #230 — it is the $1.00 trap price
    # and returns its arithmetic (see test_dogfood_fixes.py).


def test_flip_cells_match_source():
    r = record.flip_lookup(3, 0.3)
    assert (r["rate_pct"], r["n"]) == (0.7, 2301)
    r = record.flip_lookup(14, 0.05, "ETH")
    assert (r["rate_pct"], r["n"]) == (42.0, 15130)


def test_flip_conservative_row_and_unread_cells():
    r = record.flip_lookup(4, 0.3)
    assert r["row_minutes_left"] == 5 and r["row_note"]
    r = record.flip_lookup(14, 0.6)
    assert r["rate_pct"] is None
    assert record.flip_lookup(3, 2.0)["rate_pct"] is None


def test_flip_every_quoted_cell_is_quotable_and_btc_warned():
    g = record.load("flip_grid")
    for row, cells in g["rows"].items():
        for i, c in enumerate(cells):
            if c is None:
                continue
            lo, hi = g["distance_bands_pct"][i]
            r = record.flip_lookup(int(row), (lo + hi) / 2)
            assert record.quotable(r), (row, i)
            assert r["btc_warning"] and r["eth_only"]


def test_seam_pooled_bands_and_btc_extreme_is_coin_flip():
    r = record.seam_lookup(-0.7)
    assert (r["over_pct"], r["n"]) == (57.0, 702)
    r = record.seam_lookup(0.0)
    assert r["n"] == 18026 and r.get("coin_flip")
    b = record.seam_lookup(0.8, "BTC")
    assert b["over_pct"] == 50.0 and b["coin_flip"] and b["n"] == 240
    s = record.load("seam_bands")
    assert sum(x["n"] for x in s["bands"]) == s["basis"]["pairs_pooled"]


def test_every_data_file_has_source_and_commit():
    for name in ("fees", "flip_grid", "line_direction", "seam_bands", "tier_rates", "record"):
        d = record.load(name)
        srcs = d.get("source") or [s for it in d["items"] for s in it["source"]]
        assert srcs and all(s["path"] and s["file_commit"] and s["main_commit"] for s in srcs)


def test_tier_rates_have_n_at_least_30():
    # Every tier rate was withdrawn on 2026-12-17 (test_tier_rates_withdrawn.py).
    # The floor stays for any tier that carries a rate again.
    for t in record.load("tier_rates")["tiers"]:
        if t.get("rate_pct") is not None:
            assert t["n"] is not None and t["n"] >= 30, t


# --- issue #183: line basis -------------------------------------------------

def test_line_lookup_states_basis_and_matches_source_table():
    import json
    r = record.line_lookup(2, 0.15)
    assert r["basis_label"].startswith("basis: Kalshi strike")
    assert r["hold_pct"] == 94.1 and r["n"] == 102 and r["row_mark"] == "2left"
    table_path = record.KIT_ROOT.parent / "research" / "line-direction-2026-11-22" / "table.json"
    if not table_path.exists():
        pytest.skip("source table not present — kit-only copy; this comparison needs the repo tree (#198)")
    src = json.loads(table_path.read_text())
    assert record.load("line_direction")["rows"] == src["rows"]


def test_line_lookup_small_cells_are_too_few_to_quote():
    r = record.line_lookup(12, 0.6)
    assert r["hold_pct"] is None and "too few to quote" in r["reason"] and r["n"] < 30
    for row in record.load("line_direction")["rows"].values():
        for c in row["cells"]:
            assert (c["hold_pct"] is None) == (c["n"] < 30)


def test_line_lookup_conservative_row_eth_and_range():
    r = record.line_lookup(3, 0.15)
    assert r["row_minutes_left"] == 7 and "conservative" in r["row_note"]
    assert record.line_lookup(2, 0.15, "ETH")["hold_pct"] is None
    assert record.line_lookup(13, 0.15)["hold_pct"] is None
    assert record.line_lookup(2, 2.0)["hold_pct"] is None


def test_line_data_is_before_the_frozen_window():
    b = record.load("line_direction")["basis"]
    assert b["period_mst_round_close"][1] < "2026-11-22T00:00"
    assert "before 2026-11-22 00:00 MST" in b["cutoff"]


def test_open_grid_lookup_says_coinbase_open():
    assert record.flip_lookup(3, 0.3)["basis_label"].startswith("basis: Coinbase open")


def test_cli_flip_basis_line(capsys):
    import json
    from captains_kit import cli
    cli.main(["flip", "2", "0.3", "--basis", "line"])
    out = json.loads(capsys.readouterr().out)
    assert out["basis_label"].startswith("basis: Kalshi strike") and out["hold_pct"] == 100.0 and out["n"] == 66

def test_split_rule_names_its_regrade_source_and_counts():
    it = next(i for i in record.load("record")["items"] if i["id"] == "split_rule")
    assert it["n"] == 230 and it["source_label"] == "source: Papers paired regrade, not yet in repo"
    pr = it["paired_regrade"]
    assert (pr["delta_cents"], pr["ci95_cents"], pr["n_rounds"], pr["n_observations"]) == (-1.76, [-4.51, 0.87], 230, 285)
    rel = it["how_230_285_971_relate"]
    assert rel["full_in_sample"]["observations"] == rel["train"]["observations"] + rel["test_from_nov4"]["observations"] == 971
    assert rel["full_in_sample"]["rounds"] == rel["train"]["rounds"] + rel["test_from_nov4"]["rounds"] == 811
    t = rel["test_from_nov4"]
    assert round(t["split_cents"] - t["hold_cents"], 2) == t["paired_delta_cents"]
    assert any(s["path"] == "research/archive-grade-2026-11-19.md" for s in it["source"])
