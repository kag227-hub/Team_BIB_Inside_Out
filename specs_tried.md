# Specifications tried

Append every attempted specification, pilot, failure, and deviation, including null results.

| ID | Date | Attempt | Outcome |
|---|---|---|---|
| POC-000 | 2026-10-24 | Original test-model survey, nine personas, three scenarios, fixed sell-first order | 54 synthetic rows; “Hello, world X” invalid answers; 0% valid decisions/ratings; 0/27 complete pairs. No behavioral inference. |
| POC-001 | 2026-10-24 | Fixed synthetic hold/4 answers; option seed 331; fresh memory cache; remote cache off; protected run prefixes; complete-pair analysis | 54 synthetic rows; 100% valid decisions/ratings; 27/27 pairs; $0 paid spending. Zero sell gaps are expected test fixtures. |
| CONFIG-001 | 2026-10-24 | GPT-5.6 Luna and Claude Haiku 5.5; low effort; 2,048 output-token caps | Selected before paid answers. Account availability/live behavior still to be verified. |
| PAID-000 | 2026-10-24 | Paid credential preflight | Stopped because EXPECTED_PARROT_API_KEY is absent from the process environment. No paid calls. Existing local setup being checked. |

The expanded eight-emotion, three-background, repeated/reworded experiment remains planned. Pilot emotional personas have only the mid-career background; the neutral control has a generic background. Model alternatives were researched, not run. These are engineering/pilot specifications, not the frozen main-study preregistration.

## Paid pilot execution

| ID | Date | Attempt | Outcome |
|---|---|---|---|
| PAID-001 | 2026-10-24 | Colab startup with execution log inside the protected output prefix | Guard stopped execution before requests; moved execution log outside outputs. No duplicate collection. |
| PAID-002 | 2026-10-24 (2026-10-25 UTC) | Run poc_paid_20261025T012651Z; selected models, 9 personas, 3 paired scenarios, low effort, seed 331 | 108 observations; 100% valid decisions/ratings; 54/54 pairs; zero exceptions/cache hits. Expected Parrot reports $0.0307; response metadata sums to $0.030918. Raw-artifact transfer and comment review pending. |
| ANALYSIS-001 | 2026-10-24 | Correct hand-check row selection to keep model/persona/scenario/repeat fixed | The original report selected two gain rows from different models. Fixed without changing behavioral estimates; regression suite now has four passing tests. |

## Checkpoint 2 (v0)

| ID | Date | Attempt | Outcome |
|---|---|---|---|
| V0-001 | 2026-11-14 | Free synthetic run `poc_TEST_v0` (EDSL test model, same 9 personas × 3 paired scenarios) through the new offline pipeline: `run_all.py` → build_dataset → poc_analyze → make_figures → dashboard | 54 rows; 100% valid; 27/27 pairs; all effects 0 by construction. Offline rebuild identical to the collector's tidy output. Plumbing check only; no behavioral inference. |

## Main-study analysis plan

| ID | Date | Attempt | Outcome |
|---|---|---|---|
| PLAN-001 | 2026-11-17 | Froze the main-study analysis plan in `ANALYSIS_PLAN.md` v1.0 (instructor audit A2, self-audit F11): primary estimands P1 (neutral DE per model) and P2 (emotion minus background-matched neutral, per model); scenario-level sign-flip test and bootstrap; Holm within P1 (2) and P2 (16); sign-flip rule across wordings; validity and failure rules. | Written after viewing the paid pilot (disclosed in the plan, Section 0). No main-study data collected. |
| PLAN-002 | 2026-11-17 | Added S8 demand-cue ablation to `ANALYSIS_PLAN.md` (v1.1; instructor audit A3, self-audit F6): 2 × 2 of the "past price moves say nothing" sentence × EDSL's "Do not break character" instruction, for the neutral control and Embarrassment (description arm). | Planned before main-study collection. Collector (`code/poc_run.py --ablation`) and analysis (`code/cue_ablation.py`) implemented. |
| PLAN-003 | 2026-11-29 | `ANALYSIS_PLAN.md` v1.2, before any main-study collection: repeats 3 → 1 (budget: $9.58 credit vs about $10.50 for 3 repeats); option order becomes a balanced seeded assignment per scenario × wording block (seed 331); the cue ablation is its own run with all four cells (640 obs). Main study 12,240 obs. | Design change only; estimands, tests, Holm families, thresholds and claim rule unchanged. Every main-study result is labeled as 1 repeat. No main-study data collected. |

## Demand-cue ablation (audit A3)

| ID | Date | Attempt | Outcome |
|---|---|---|---|
| ABL-000 | 2026-11-17 | Free synthetic run `poc_TEST_ablation_v0`: `neutral_generic` + `embarrassment_mid_desc` × 3 paired scenarios × 4 cue cells, EDSL test model | 48 rows; 100% valid; 24/24 pairs; all effects 0 by construction. Rendered prompts checked: the system line appears only when `cue_system_line = 1` and the past-moves clause only when `cue_past_moves = 1`; option order is the same across cue cells. Standard (non-ablation) prompts and hashes are unchanged from `poc_TEST_v0`. Plumbing check only. |

## Main study (audit B1)

| ID | Date | Attempt | Outcome |
|---|---|---|---|
| MAIN-TEST-001 | 2026-11-29 | Free synthetic dry runs of the v1.2 main design with EDSL's test model: `main_TEST_v1` (51 personas × 20 scenarios × 2 versions × 3 wordings, one test model) and `main_TEST_ablation_v1` (2 personas × 20 scenarios × 2 versions × 4 cue cells). Then `run_all.py`, the test suite and the dashboard. | 6,120 and 320 rows; 100% valid; 3,060/3,060 main pairs; all effects 0 and p = 1 by construction. `main_analysis.py` and `cue_ablation.py` ran end to end, every dashboard page rendered with the export loaded, the pilot export rebuilt byte for byte, and 25/25 tests passed. Plumbing check only. The synthetic runs were deleted afterwards (3.8 MB raw) and are not committed. |
| MAIN-001 | 2026-11-29 | Paid main run `main_v1` (plan v1.2: 51 personas × 20 scenarios × 2 versions × 3 wordings × 2 models, 1 repeat), cap $7.00, EDSL estimate $5.41. | 12,240 observations, 0 server-cache hits, 100% valid decisions. Kept as the confirmatory run. |
| ABL-001 | 2026-11-30 | Paid cue ablation `main_ablation_v1` (2 personas × 20 scenarios × 2 versions × 4 cue cells, w1), cap $1.50. | **Superseded.** All 160 both-cues observations were Expected Parrot server-cache hits: their prompts are identical to `main_v1` w1, and `disable_remote_cache=True` alone did not bypass the server cache in EDSL 1.0.9. The other 480 rows were fresh. Not analyzed; raw files kept in `data/superseded/main_ablation_v1/` for transparency. Fix: `fresh=True` on paid runs (commit c569d5b). |
