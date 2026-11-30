# Response to the instructor audit (Checkpoint 3)

Replies to the Checkpoint 3 instructor audit (`audits/04_instructor_audit.md`, commit `f42e473` on branch `instructor-audit-cp3`). The audit had one new finding, B1. No CP2 findings were still open.

## B1 · Blocking · The main study hasn't been collected

**Status: fixed.** The main study and the cue ablation are collected, committed, and rebuilt by `run_all.py`.

### What we ran

| Run | Design | Observations | Started (UTC) | Cap | EDSL estimate | Recorded cost* | Server-cache hits | Valid decisions |
|---|---|---:|---|---:|---:|---:|---:|---:|
| `main_v1` | 51 personas × 20 scenarios × 2 versions × 3 wordings × 2 models, 1 repeat | 12,240 | 2026-11-30 03:37:29 | $7.00 | $5.41 | $3.68 | 0 | 100% |
| `main_ablation_v2` | `neutral_mid` + `embarrassment_mid_desc` × 20 scenarios × 2 versions × 4 cue cells, w1, 2 models | 640 | 2026-11-30 14:11:30 | $1.50 | $0.25 | $0.18 | 0 | 100% |

\*Sum of the per-call `*_cost` fields in each run's `raw_results.csv.gz`.

The models are `gpt-5.6-luna` and `claude-haiku-5-5`, the same as in the pilot.

### The plan predates collection

`ANALYSIS_PLAN.md` v1.2 was committed in `3782d5d` at 2026-11-29T21:49:51−05:00, which is 2026-11-30 02:49:51 UTC.

- `main_v1` started 47 minutes later, at 03:37:29 UTC.
- `main_ablation_v2` started at 14:11:30 UTC.

Both `started_utc` values are in `data/raw/<run_id>/manifest.json`. The commit date of `3782d5d` stays the same after this branch merges into `main`.

v1.2 differs from v1.1 in three design points. It was committed before any main-study API call, and it is logged as PLAN-003 in `specs_tried.md`:

1. **1 repeat per cell instead of 3.** This is a deviation from the original plan, and it is disclosed wherever results appear: the report, the dashboard, the README and STATUS.md. Inference resamples the 20 base scenarios, so the width of the intervals does not depend on the number of repeats.
2. Option order is balanced within each scenario × wording block.
3. The ablation is a separate 4-cell run of 640 observations.

### Commits

| Commit | What |
|---|---|
| `97137c1` | Ablation reuses the main w1 option order; cost-cap key fix |
| `3782d5d` | **ANALYSIS_PLAN.md v1.2** (frozen before collection) |
| `874aa16` | Shared recitation flags (`code/comment_flags.py`) |
| `ded3b5e` | `code/main_analysis.py` (plan sections 2–6) and `tests/test_main_analysis.py` |
| `3dda452` | `run_all.py` routes main runs and writes `outputs/public_main.json` |
| `3335b04` | Dashboard main-study pages; pilot pages relabeled "Pilot (October)" |
| `c761ea9` | MAIN-TEST-001: free synthetic dry run |
| `315fb08` | **Raw answers of `main_v1`** |
| `c569d5b` | `fresh=True` on paid runs (see the cache incident below) |
| `7c3e895` | `main_ablation_v1` retired; MAIN-001 and ABL-001 logged |
| `0e4bb08` | **Raw answers of `main_ablation_v2`** |
| `c6fbb26` | Rebuilt outputs |

### How to check

Run these commands from a fresh clone:

```bash
python run_all.py
python -m pytest -q
```

The first rebuilds every committed run and writes the following files:
- `outputs/main_v1_main_primary.csv`: P1 and P2 with Holm-adjusted p-values and bootstrap intervals.
- `outputs/main_v1_main_report.md`.
- `outputs/main_ablation_v2_cue_ablation.csv`.
- `outputs/public_main.json`.

The test suite has 25 tests and all of them pass. `outputs/public_paid_pilot.json` still rebuilds byte for byte.

To recompute P1 from the raw answers, use the complete gain/loss pairs of the neutral personas. Group them by `model_id`, take the mean of (gain sell − loss sell) within each scenario, and then take the mean of those values over the 20 scenarios.

### Primary results (`outputs/main_v1_main_primary.csv`)

- **P1, neutral personas.** Both models show a **reverse** disposition effect.
  - Claude Haiku 5.5: −25.0 pp, 95% CI [−33.3, −16.1].
  - GPT-5.6 Luna: −37.2 pp, 95% CI [−45.0, −29.4].

  Both are Holm-significant and have a robust sign across the three wordings. Odean's human benchmark is +5.0 pp, which is a descriptive comparison only.
- **P2, emotion minus same-background neutral.** There are 16 tests, Holm-adjusted.
  - **Claude Haiku 5.5:** three predicted shifts are hits:
    - Embarrassment +51.9 pp;
    - Sadness +33.6 pp;
    - Joy +24.2 pp.

    Fear is also significant, at +21.9 pp, but it had no directional prediction.
  - **GPT-5.6 Luna:** only Fear is significant, at +23.9 pp, again with no directional prediction. Every predicted shift is "not detected".
- **Validity.** Decisions and ratings were 100% valid, there were 0 incomplete pairs, and no cell warnings were triggered.

### Cache incident: `main_ablation_v1` superseded

The first paid ablation, `main_ablation_v1` (started 04:33:59 UTC), came back with all 160 both-cues observations served from Expected Parrot's server cache. Their prompts are identical to `main_v1` w1. Our script passed `disable_remote_cache=True`, but in EDSL 1.0.9 this does not bypass the server cache; `fresh=True` is also required.

- The other 480 rows of v1 were fresh. The fresh calls cost about $0.14.
- We did not analyze v1. Its raw files are kept in `data/superseded/main_ablation_v1/` for transparency, and the incident is logged as ABL-001 in `specs_tried.md`.
- The rerun, `main_ablation_v2`, used `fresh=True` and had 0 cache hits. It has the same design and the same cap. It is the only ablation that `run_all.py` analyzes.

`main_v1` itself had 0 cache hits, so it is unaffected.

### Still disclosed as limitations

- **1 repeat instead of 3** (plan v1.2).
- **The cue ablation (S8) is exploratory.** It has 20 pairs per cell, so its intervals are wide.
- **Recitation flags.** The `mentions_theory` regex flags up to 22.8% of comments in some cells. This is a screen, not proof of recitation. `outputs/main_v1_main_comment_sample.csv` holds 10 comments per model for reading by hand.
