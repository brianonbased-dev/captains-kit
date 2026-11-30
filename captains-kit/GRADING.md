# GRADING: how the kit itself is graded

**Ship rule:** a feature that can't say how it's graded doesn't ship. Each feature below names its metric, its pass bar and where the evidence comes from. **No kit grade uses Nov 22–29 settlement outcomes.** That week is reserved for the pre-registered grades decided at the Nov 30 gate. Kit grades start on windows opening Nov 30 00:00 MST or later, or use archive windows before Nov 22.

| Feature | Metric | Pass bar | Evidence |
|---|---|---|---|
| Core docs and adapters | Number-audit pass rate: share of % and n= values that trace to `core/data` | 100% on every core doc (enforced in tests and `kit doctor` step 7) | `kit audit`, test `test_every_core_doc_passes_number_audit` |
| Kit outputs (agent reports, review Pages, coach replies) | Number-audit pass rate on a sample of 30 outputs per family per week | ≥ 95%, and every unmatched number either sourced or removed | `kit audit` on saved outputs; misses logged with family and file |
| Logbook | Journal-before-settle compliance: share of settled windows whose `read` was stamped before `close_time` | 100% (tool-enforced). Also track **coverage**: settled windows with a read / windows the agent was awake for, target ≥ 90% | `logbook-read`; `chain_ok` must be true |
| Logbook | Fee honesty: every position row has `fee_dollars` and `slippage_dollars` matching `fee()` | 100% | recompute from rows |
| Adapters | Parity: `kit doctor --family <f>` from zero, plus the DOGFOOD parity checklist | ALL PASS in every family; every one-family-only capability has an issue or a core alternative | Dogfood Captain's onboarding passes |
| Local small model | Prompt ≤ 1,500 tokens; completes ONBOARDING step 6 with a valid read | Both | test `test_local_prompt_is_lean`; one logged run per kit change |
| Lighthouse and urgency | Banned-phrase lint on kit text; manual review of 30 coach replies per family per week for directives, urgency or profit promises | 0 hits | test `test_lighthouse_and_urgency_lint_on_kit_text`; review log |
| Dogfood issues | Issue precision: accepted (fixed, or confirmed and kept open) ÷ (accepted + closed as invalid or duplicate) | ≥ 80% over the first 20 resolved issues; below 60% pauses filing for a review | GitHub issue states and labels |
| Dogfood issues | Duplicate rate: filed issues later marked duplicate | ≤ 10% | GitHub |
| Onboarding | Time and steps from zero to `doctor: ALL PASS`, per family | Every step's check is mechanical; any manual-only step is an issue | Dogfood onboarding log |
| Tools | `pytest` in `tools/` | All pass on every kit change | `python3 -m pytest -q` |

## What the kit is *not* graded on
- **Paper P&L.** The record says the edges measured so far are near coin-flips, so a kit that "makes money on paper" over a short window is noise. P&L and Brier against the market are reported in every review, but they are not a kit pass/fail. The harness A/B test (pre-registered in PR #137, first eligible windows from Nov 30) is the place where agent performance with and without the playbook is graded.
- **Any rate with n under 30.** Reported as "too few to quote".

## Known limits of these graders
- `number_audit` checks percentages and `n=` counts only. Cent prices, dollar amounts and bare counts ("1,266 rounds") are not matched, so those need the manual review.
- Matching is by value, not meaning: a correct-looking 0.7% quoted for the wrong cell would pass. The 30-output review samples for this.
- Journal compliance is enforced by the tool's clock. An agent that never writes a read leaves no row to fail, which is why coverage is tracked separately.
