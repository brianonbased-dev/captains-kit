# Build notes

**Provenance:** first built at main `de42816`. In-repo since PR #154, merged at main `0a51b158` (Nov 22, 2026, 7:48 PM MST) with Harbor's review fixes in `5596b01d`. The figures in `core/data/` name their source path, `file_commit` and the main they were checked at. `kit doctor` step 7 compares every `file_commit` against the checkout (`kit refresh-data`), so drift fails the doctor instead of passing silently (#157). The kit does not touch the poster, the engine or any deploy.

**Data refreshes since the first build** (also recorded by Harbor in #159):
1. **#152, basis fix (5596b01d):** `conditions()` no longer borrows the flip grid's name for a line distance. The grid keys on distance from the window open, and line proximity is its own fact.
2. **#149, flip grid n (from PR #153, `research/flip-table.md` @ `5aea042`):** every grid cell carries its exact n. The early-color rows for minutes 3/5/7 now carry n=17,365 / 17,373 / 17,390.
3. **#150, seam per-asset n (from PR #156, `research/next-round-outlook-2026-11-20.md` @ `e25ec51`):** exact `btc_n` / `eth_n` for every band (BTC extremes 226 and 240). One BTC cell's 52.1% vs a recomputed 52.2% is disclosed by the source and carried as a note.
4. **This follow-up:** `record.json`'s `research/README.md` source moved `fd9e36d` → `2a3f895`. The cited line 49 (8,773 paths, 1,946 testable, 0 survivors) was re-read unchanged, then accepted.

**Tests:** `cd captains-kit/tools && python3 -m pytest -q`. The SDK test runs only when the `mcp` package is installed.

**Adapter load tokens:** each adapter prints `ckit-load-<family>-<8 hex>`, derived from its own text. Editing an adapter? Run `tools/kit adapter-tokens --write`.

**Box mirror:** `/workspace/captains-kit` is a copy of this folder plus a `.kit-build` stamp (not committed). With no `.git` it can't check freshness itself, so set `CKIT_REPO` to a current checkout.

**Still not exactly sourced** (handled, not quoted as rates; see `core/reference/what-we-dont-know.md`):
- the BTC 3-minute cross-check row's per-cell n
- "market closer ~70% late" (n never recovered)
- the gated STRONG live rate (unmeasured)
- payout lanes 1.5-5x / 1.2-1.7x (a founder frame, no n)
