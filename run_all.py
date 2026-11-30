"""
Rebuild every output from the committed raw data. No API calls, no spending.

    python run_all.py

For each run folder in data/raw/ that contains raw_results.csv or raw_results.csv.gz:
  1. delete that run's old files in outputs/          (rebuild from scratch)
  2. code/build_dataset.py  raw EDSL results -> outputs/<run_id>_responses.csv
  Pilot runs (manifest has no study, or study == "pilot"):
  3. code/poc_analyze.py    validity, matched pairs, sell rates, cost -> *_feasibility.md, *_rates.csv
  4. code/make_figures.py   headline table + figure -> *_summary_table.*, *_disposition_by_persona.png
  5. code/cue_ablation.py   (cue-ablation runs only, audit A3) DE with/without each cue -> *_cue_ablation.*
  Main-study runs (manifest study == "main", ANALYSIS_PLAN.md v1.2):
  3. code/main_analysis.py  design "main": P1/P2, sign-flip, Holm -> *_main_*.csv/.md/.png/.json
     code/cue_ablation.py   design "cue_ablation": the 2 x 2 cue cells -> *_cue_ablation.*
Then writes outputs/runs.json, regenerates the pilot dashboard export from the paid run named in
the committed export, and writes outputs/public_main.json from the PAID main run only (with the
paid main cue ablation attached, if it exists).

Collecting NEW responses is a separate, deliberate step that costs money:
    python code/poc_run.py --run-id <new_id>       (paid; asks for confirmation)
    python code/poc_run.py --test --run-id <id>    (free synthetic plumbing check)
"""

import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW_DIR, OUTPUTS = ROOT / "data" / "raw", ROOT / "outputs"


def step(*args: str) -> None:
    subprocess.run([sys.executable, *args], cwd=ROOT, check=True,
                   stdout=subprocess.DEVNULL if args[0].endswith("poc_analyze.py") else None)


def write_public_main(summary: list[dict]) -> None:
    """outputs/public_main.json from the one paid main-study run (never a synthetic one)."""
    paid = [r for r in summary if r.get("study") == "main" and not r["is_test"]]
    mains = [r for r in paid if r["design"] == "main"]
    ablations = [r for r in paid if r["design"] == "cue_ablation"]
    public = OUTPUTS / "public_main.json"
    if not mains:
        print("No paid main-study run yet: outputs/public_main.json not written (dashboard shows 'pending').")
        return
    if len(mains) > 1 or len(ablations) > 1:
        raise SystemExit("More than one paid main (or main ablation) run in data/raw/. ANALYSIS_PLAN.md 5.8: "
                         "one frozen run; move superseded runs out before rebuilding.")
    payload = json.loads((OUTPUTS / f"{mains[0]['run_id']}_main_dashboard.json").read_text(encoding="utf-8"))
    if ablations:
        abl = ablations[0]["run_id"]
        table = pd.read_csv(OUTPUTS / f"{abl}_cue_ablation.csv")
        payload["cue_ablation"] = dict(run_id=abl, started_utc=ablations[0]["started_utc"],
                                       observations=ablations[0]["n_observations"],
                                       rows=json.loads(table.to_json(orient="records", double_precision=6)))
    public.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    print(f"[public_main] wrote {public.relative_to(ROOT)} from {mains[0]['run_id']}"
          + (f" + {ablations[0]['run_id']}" if ablations else ""))


def main() -> None:
    runs = sorted(d.name for d in RAW_DIR.iterdir()
                  if (d / "raw_results.csv").exists() or (d / "raw_results.csv.gz").exists())
    if not runs:
        raise SystemExit("No raw runs found in data/raw/. See README, 'Data'.")
    OUTPUTS.mkdir(exist_ok=True)

    summary = []
    for run_id in runs:
        for old in OUTPUTS.glob(f"{run_id}_*"):
            old.unlink()
        step("code/build_dataset.py", run_id)
        manifest = json.loads((RAW_DIR / run_id / "manifest.json").read_text())
        study, design = manifest.get("study", "pilot"), manifest.get("design")
        if study == "main":
            step("code/cue_ablation.py" if design == "cue_ablation" else "code/main_analysis.py", run_id)
        else:
            step("code/poc_analyze.py", f"outputs/{run_id}_responses.csv")
            print(f"[poc_analyze] wrote outputs/{run_id}_feasibility.md, _rates.csv, _cost_projection.csv")
            step("code/make_figures.py", run_id)
            if design == "cue_ablation":
                step("code/cue_ablation.py", run_id)
        row = dict(run_id=run_id, is_test=bool(manifest["is_test"]),
                   started_utc=manifest["started_utc"], models=manifest["models"],
                   n_observations=manifest["n_observations"])
        if study == "main":  # pilot rows stay exactly as before
            row.update(study="main", design=design)
        summary.append(row)

    # Keep the public export tied to its explicit run, even when other runs exist.
    export_path = OUTPUTS / "public_paid_pilot.json"
    if export_path.exists():
        export_run = json.loads(export_path.read_text(encoding="utf-8"))["run_id"]
        if not any(r["run_id"] == export_run and not r["is_test"] for r in summary):
            raise SystemExit(f"Missing paid raw run required by public export: {export_run}")
        step("code/export_public_pilot.py", f"outputs/{export_run}_responses.csv", str(export_path))

    write_public_main(summary)

    real = [r for r in summary if not r["is_test"]]
    primary = (real or summary)[-1]["run_id"]
    (OUTPUTS / "runs.json").write_text(json.dumps(dict(primary_run=primary, runs=summary), indent=2))
    print(f"\nDone. {len(runs)} run(s) rebuilt. Primary analysis run: {primary}")
    if not real:
        print("WARNING: only synthetic runs are in data/raw/. Add the paid pilot's raw files "
              "(see README) to get behavioral results.")


if __name__ == "__main__":
    main()
