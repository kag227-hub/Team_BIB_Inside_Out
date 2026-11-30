"""
Main-study analysis, exactly as frozen in ANALYSIS_PLAN.md (v1.2), Sections 2-6. No API calls.

Usage (from the repo root)
  python code/main_analysis.py main_v1

Reads   outputs/<run_id>_responses.csv   (written by code/build_dataset.py)
Writes  outputs/<run_id>_main_primary.csv     P1 (2) and P2 (16): estimate, 95% CI, raw and Holm p,
                                               sign label, claim rule, hit/miss vs the prediction
        outputs/<run_id>_main_by_wording.csv  every primary estimand by wording (and P2 by arm)
        outputs/<run_id>_main_secondary.csv   S1-S7, labeled exploratory, BH q-values
        outputs/<run_id>_main_validity.csv    validity by model x emotion x arm, warnings, bounds
        outputs/<run_id>_main_comment_sample.csv  10 comments per model to read by hand (5.9)
        outputs/<run_id>_main_report.md       all of the above for people
        outputs/<run_id>_main_forest.png      P1 per model (Odean reference) and P2 with 95% CIs
        outputs/<run_id>_main_dashboard.json  aggregate export the dashboard reads

Definitions (ANALYSIS_PLAN.md)
  pair      model x persona x scenario x wording x repeat; d = sell_gain - sell_loss in {-1, 0, 1}.
            Complete pairs only (both decisions valid). Invalid answers are NaN, never "hold".
  weights   equal at every level: repeats, then wordings, then scenarios, then backgrounds/arms.
  P1        per model: neutral DE over the 3 background-matched neutrals x 20 scenarios x 3 wordings.
  P2        per model x emotion: DE(emotion, background, arm, wording) - DE(neutral of the same
            background, same wording), averaged over backgrounds x arms x wordings.
  inference every estimand is first reduced to 20 scenario-level values. p = exact two-sided
            sign-flip test (all 2^n sign patterns); 95% CI = percentile bootstrap over scenarios
            (B = 10,000, seed 331; a fresh generator per estimand, so results do not depend on
            the order estimands are computed in). Holm within P1 and within P2.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from comment_flags import FLAGS

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"

B, SEED, ALPHA = 10_000, 331, 0.05
ODEAN_PP = 5.0  # Odean (1998), Table I, entire year: PGR 0.148 - PLR 0.098
PLAN = "ANALYSIS_PLAN.md v1.2"
DEVIATION = ("1 repeat per cell (plan v1.2; the original plan had 3). Inference resamples the 20 "
             "base scenarios, so the interval width does not depend on the number of repeats.")
EMOTIONS = ["Joy", "Sadness", "Anger", "Fear", "Disgust", "Anxiety", "Envy", "Embarrassment"]
PREDICTED = {"Joy": "+", "Sadness": "+", "Anger": "+", "Embarrassment": "+",
             "Disgust": "-", "Envy": "-", "Fear": "ambiguous", "Anxiety": "ambiguous"}
ARMS = ["character_name", "emotion_description"]
INVALID_WARN, GAP_WARN, MODEL_FAIL = 0.10, 0.05, 0.80
CELL = ["model_id", "persona_id", "emotion", "background", "prompt_arm", "is_control",
        "scenario_id", "wording_id", "abs_return_pct"]


# ---------------------------------------------------------------- inference

def sign_flip_p(x) -> float:
    """Exact two-sided sign-flip p-value for mean(x) = 0: share of all 2^n sign patterns whose
    |sum| is at least the observed |sum| (the observed pattern included)."""
    x = np.asarray(x, dtype=float)
    if len(x) == 0:
        return np.nan
    sums = np.zeros(1)
    for v in x:  # doubling: after k steps, sums holds all 2^k signed partial sums
        sums = np.concatenate([sums + v, sums - v])
    obs = abs(x.sum())
    return float(np.mean(np.abs(sums) >= obs - 1e-9 * max(1.0, obs)))


def bootstrap_ci(x) -> tuple[float, float]:
    """95% percentile bootstrap of the mean over scenarios (B = 10,000, fresh seed-331 generator)."""
    x = np.asarray(x, dtype=float)
    if len(x) < 2:
        return np.nan, np.nan
    idx = np.random.default_rng(SEED).integers(0, len(x), size=(B, len(x)))
    lo, hi = np.percentile(x[idx].mean(axis=1), [2.5, 97.5])
    return float(lo), float(hi)


def holm(p) -> np.ndarray:
    """Holm step-down adjusted p-values (NaN entries are left out of the family)."""
    p = np.asarray(p, dtype=float)
    out = np.full(len(p), np.nan)
    ok = np.flatnonzero(~np.isnan(p))
    order = ok[np.argsort(p[ok], kind="stable")]
    m, running = len(order), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * p[i]))
        out[i] = running
    return out


def bh(p) -> np.ndarray:
    """Benjamini-Hochberg q-values (NaN entries are left out)."""
    p = np.asarray(p, dtype=float)
    out = np.full(len(p), np.nan)
    ok = np.flatnonzero(~np.isnan(p))
    order = ok[np.argsort(p[ok], kind="stable")]
    m, running = len(order), 1.0
    for rank in range(m - 1, -1, -1):
        i = order[rank]
        running = min(running, p[i] * m / (rank + 1))
        out[i] = running
    return out


def infer(scen: pd.Series, scale: float = 100.0, test: bool = True) -> dict:
    """Estimate, CI and p from scenario-level values (scale 100 turns shares into pp)."""
    x = scen.dropna().to_numpy()
    lo, hi = bootstrap_ci(x)
    return dict(estimate=scale * x.mean() if len(x) else np.nan,
                ci95_lo=scale * lo, ci95_hi=scale * hi,
                p_raw=sign_flip_p(x) if test else np.nan, n_scenarios=len(x))


# ---------------------------------------------------------------- pairs and estimands

def add_flags(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for name, pat in FLAGS.items():
        df[name] = df["decision_comment"].fillna("").astype(str).str.contains(pat, case=False, regex=True)
    return df


def make_pairs(df: pd.DataFrame, value: str = "sell", valid: str = "sell_valid") -> pd.DataFrame:
    """One row per complete gain/loss pair, d = value_gain - value_loss."""
    ids = CELL + ["repeat"]
    v = df[df[valid].astype(bool)]
    wide = v.pivot_table(index=ids, columns="version", values=value, aggfunc="first")
    wide = wide.reindex(columns=["gain", "loss"]).dropna()
    flags = df.groupby(ids)["mentions_theory"].any() if "mentions_theory" in df else None
    out = wide.assign(d=wide["gain"] - wide["loss"]).reset_index()
    if flags is not None:
        out = out.merge(flags.rename("flagged").reset_index(), on=ids, how="left")
    return out


def cells(P: pd.DataFrame) -> pd.DataFrame:
    """DE per model x persona x scenario x wording (repeats averaged first)."""
    return P.groupby(CELL, dropna=False)["d"].mean().reset_index()


def neutral_scen(C: pd.DataFrame, model: str, wording=None, background=None) -> pd.Series:
    """P1 scenario-level values: neutral DE, averaged over wordings, then backgrounds."""
    n = C[(C.model_id == model) & (C.is_control == 1)]
    if wording is not None:
        n = n[n.wording_id == wording]
    if background is not None:
        n = n[n.background == background]
    n = n[["background", "scenario_id", "wording_id", "d"]]
    s = n.groupby(["background", "scenario_id"])["d"].mean().groupby("scenario_id").mean()
    return s


def shift_scen(C: pd.DataFrame, model: str, emotion: str, wording=None, arm=None,
               background=None) -> pd.Series:
    """P2 scenario-level values: emotion DE minus the same-background neutral DE (same wording),
    averaged over wordings, then over backgrounds x arms."""
    e = C[(C.model_id == model) & (C.emotion == emotion) & (C.is_control == 0)]
    n = C[(C.model_id == model) & (C.is_control == 1)]
    for col, val in (("wording_id", wording), ("prompt_arm", arm), ("background", background)):
        if val is not None:
            e = e[e[col] == val]
            if col != "prompt_arm":
                n = n[n[col] == val]
    m = e.merge(n[["background", "scenario_id", "wording_id", "d"]],
                on=["background", "scenario_id", "wording_id"], suffixes=("", "_neutral"),
                validate="many_to_one")
    m["diff"] = m["d"] - m["d_neutral"]
    return (m.groupby(["background", "prompt_arm", "scenario_id"])["diff"].mean()
             .groupby("scenario_id").mean())


def arm_contrast_scen(C: pd.DataFrame, model: str, emotion: str) -> pd.Series:
    """S1: character-name minus description DE, same background and wording."""
    e = C[(C.model_id == model) & (C.emotion == emotion) & (C.is_control == 0)]
    w = e.pivot_table(index=["background", "scenario_id", "wording_id"], columns="prompt_arm",
                      values="d").reindex(columns=ARMS).dropna()
    diff = (w["character_name"] - w["emotion_description"]).rename("diff").reset_index()
    return (diff.groupby(["background", "scenario_id"])["diff"].mean()
                .groupby("scenario_id").mean())


def all_persona_scen(C: pd.DataFrame, model: str, magnitude=None) -> pd.Series:
    """S4: DE averaged equally over wordings, then all 51 persona prompts."""
    c = C[C.model_id == model]
    if magnitude is not None:
        c = c[c.abs_return_pct == magnitude]
    return c.groupby(["persona_id", "scenario_id"])["d"].mean().groupby("scenario_id").mean()


def sign_label(pooled: float, parts: list[dict]) -> str:
    """ANALYSIS_PLAN.md, Section 4. 'sign flip' wins; else 'robust' if every part has the pooled
    estimate's (non-zero) sign; else 'unstable'."""
    if any(p["ci95_lo"] > 0 for p in parts) and any(p["ci95_hi"] < 0 for p in parts):
        return "sign flip"
    s = np.sign(pooled)
    if s != 0 and all(np.sign(p["estimate"]) == s for p in parts):
        return "robust"
    return "unstable"


def prediction_result(emotion: str, est: float, p_holm: float) -> str:
    pred = PREDICTED.get(emotion)
    if pred is None or np.isnan(p_holm):
        return "not applicable"
    if p_holm >= ALPHA:
        return "not detected"
    if pred == "ambiguous":
        return "significant (no directional prediction)"
    return "hit" if (est > 0) == (pred == "+") else "miss"


# ---------------------------------------------------------------- validity (Section 5)

def validity_table(df: pd.DataFrame, P: pd.DataFrame) -> pd.DataFrame:
    g = df.assign(invalid=~df["sell_valid"].astype(bool))
    rows = []
    for (m, e, a), x in g.groupby(["model_id", "emotion", "prompt_arm"]):
        pairs = x.groupby(["persona_id", "scenario_id", "wording_id", "repeat"])["invalid"].any()
        rows.append(dict(model_id=m, emotion=e, prompt_arm=a, n_rows=len(x),
                         sell_valid_share=x["sell_valid"].mean(), rating_valid_share=x["rating_valid"].mean(),
                         invalid_share_gain=x.loc[x.version == "gain", "invalid"].mean(),
                         invalid_share_loss=x.loc[x.version == "loss", "invalid"].mean(),
                         pairs_expected=len(pairs), complete_pairs=int((~pairs).sum()),
                         incomplete_pairs=int(pairs.sum()),
                         mentions_theory_share=x["mentions_theory"].mean(),
                         breaks_character_share=x["breaks_character"].mean()))
    return pd.DataFrame(rows)


def impute(df: pd.DataFrame, emotion_dir: str, neutral_dir: str | None) -> pd.DataFrame:
    """Worst-case fill for invalid decisions. 'up' = invalid gain -> sell, invalid loss -> hold;
    'down' = the reverse. Neutral rows use neutral_dir (None leaves them as observed)."""
    out = df.copy()
    inv = ~out["sell_valid"].astype(bool)
    for rows, direction in ((out.is_control == 0, emotion_dir), (out.is_control == 1, neutral_dir)):
        if direction is None:
            continue
        gain_val, loss_val = (1, 0) if direction == "up" else (0, 1)
        out.loc[inv & rows & (out.version == "gain"), "sell"] = gain_val
        out.loc[inv & rows & (out.version == "loss"), "sell"] = loss_val
        out.loc[inv & rows, "sell_valid"] = True
    return out


# ---------------------------------------------------------------- main

def analyze(df: pd.DataFrame) -> dict:
    assert "wording_id" in df.columns, "main_analysis needs a main-design run (wording_id column)"
    assert df["run_id"].nunique() == 1, "analyze one run at a time"
    assert set(df["version"]) <= {"gain", "loss"}
    assert (df[["cue_past_moves", "cue_system_line"]] == 1).all().all(), \
        "cue-ablation cells belong in code/cue_ablation.py, not the primary analysis"
    df = add_flags(df)
    df["is_control"] = df["is_control"].astype(int)
    P = make_pairs(df)
    C = cells(P)
    models = sorted(df["model_id"].unique())

    # 5.6 model failure rule: < 80% valid decisions -> not interpretable, left out of Holm
    valid_share = df.groupby("model_id")["sell_valid"].mean()
    interpretable = {m: bool(valid_share[m] >= MODEL_FAIL) for m in models}

    prim, by_w = [], []
    for m in models:
        specs = [("P1", "Neutral", lambda **k: neutral_scen(C, m, **k), True)]
        specs += [("P2", e, (lambda e: lambda **k: shift_scen(C, m, e, **k))(e), False) for e in EMOTIONS]
        for fam, emo, fn, is_p1 in specs:
            r = infer(fn())
            wparts = []
            for w in sorted(df.wording_id.unique()):
                wr = infer(fn(wording=w), test=False)
                wparts.append(wr)
                by_w.append(dict(family=fam, model_id=m, emotion=emo, split="wording", level=w,
                                 **{k: wr[k] for k in ("estimate", "ci95_lo", "ci95_hi", "n_scenarios")}))
            aparts = []
            if not is_p1:
                for a in ARMS:
                    ar = infer(fn(arm=a), test=False)
                    aparts.append(ar)
                    by_w.append(dict(family=fam, model_id=m, emotion=emo, split="arm", level=a,
                                     **{k: ar[k] for k in ("estimate", "ci95_lo", "ci95_hi", "n_scenarios")}))
            n_pairs = int(len(P[(P.model_id == m) & ((P.is_control == 1) | (P.emotion == emo))]))
            prim.append(dict(family=fam, model_id=m, emotion=emo,
                             predicted_sign="not applicable" if is_p1 else PREDICTED[emo], **r, n_pairs=n_pairs,
                             wording_label=sign_label(r["estimate"], wparts),
                             arm_label="not applicable" if is_p1 else sign_label(r["estimate"], aparts),
                             model_interpretable=interpretable[m],
                             odean_pp=ODEAN_PP if is_p1 else np.nan,
                             minus_odean_pp=r["estimate"] - ODEAN_PP if is_p1 else np.nan))
    prim = pd.DataFrame(prim)
    prim["p_holm"] = np.nan
    for fam in ("P1", "P2"):
        mask = (prim.family == fam) & prim.model_interpretable
        prim.loc[mask, "p_holm"] = holm(prim.loc[mask, "p_raw"].to_numpy())
    prim["claim_direction"] = (prim["p_holm"] < ALPHA) & (prim["wording_label"] == "robust")
    prim["prediction_result"] = [
        "not applicable" if f == "P1" else prediction_result(e, est, p)
        for f, e, est, p in zip(prim.family, prim.emotion, prim.estimate, prim.p_holm)]
    prim.loc[~prim.model_interpretable, "prediction_result"] = "not interpretable (<80% valid)"

    # 5.5 cell warnings and worst-case bounds (model x emotion cells, neutral included)
    val = validity_table(df, P)
    g = df.assign(invalid=~df["sell_valid"].astype(bool))
    cw = []
    for (m, e), x in g.groupby(["model_id", "emotion"]):
        inv = x["invalid"].mean()
        gap = abs(x.loc[x.version == "gain", "invalid"].mean() - x.loc[x.version == "loss", "invalid"].mean())
        flagged = bool(inv > INVALID_WARN or gap > GAP_WARN)
        row = dict(model_id=m, emotion=e, invalid_share=inv, gain_loss_invalid_gap=gap, cell_warning=flagged,
                   bound_lo_pp=np.nan, bound_hi_pp=np.nan)
        if flagged:
            if e == "Neutral":
                lo = neutral_scen(cells(make_pairs(impute(df, "down", "down"))), m)
                hi = neutral_scen(cells(make_pairs(impute(df, "up", "up"))), m)
            else:
                lo = shift_scen(cells(make_pairs(impute(df, "down", "up"))), m, e)
                hi = shift_scen(cells(make_pairs(impute(df, "up", "down"))), m, e)
            row.update(bound_lo_pp=100 * lo.mean(), bound_hi_pp=100 * hi.mean())
        cw.append(row)
    cw = pd.DataFrame(cw)
    val = val.merge(cw, on=["model_id", "emotion"], how="left", validate="many_to_one")
    val["model_valid_share"] = val["model_id"].map(valid_share)
    val["model_interpretable"] = val["model_id"].map(interpretable)

    # Section 6: exploratory
    sec = []

    def add(analysis, m, scen, units="pp", scale=100.0, test=True, **labels):
        sec.append(dict(analysis=analysis, model_id=m, **labels, units=units, **infer(scen, scale, test)))

    PR = make_pairs(df, "sell_rating", "rating_valid")
    CR = cells(PR)
    PS5 = P[~P["flagged"].fillna(False).astype(bool)]
    CS5 = cells(PS5)
    for m in models:
        for e in EMOTIONS:
            add("S1 arm contrast (name - description)", m, arm_contrast_scen(C, m, e), emotion=e)
        add("S2 rating gap: P1", m, neutral_scen(CR, m), units="rating points", scale=1.0, emotion="Neutral")
        for e in EMOTIONS:
            add("S2 rating gap: P2", m, shift_scen(CR, m, e), units="rating points", scale=1.0, emotion=e)
        for b in sorted(df.background.unique()):
            for e in EMOTIONS:
                add("S3 shift by background", m, shift_scen(C, m, e, background=b), emotion=e, background=b)
        for mag in sorted(df.abs_return_pct.unique()):
            add("S4 neutral DE by magnitude", m, neutral_scen(C[C.abs_return_pct == mag], m),
                emotion="Neutral", magnitude=mag)
            add("S4 all-persona DE by magnitude", m, all_persona_scen(C, m, mag),
                emotion="All personas", magnitude=mag)
        add("S5 without recitation: P1", m, neutral_scen(CS5, m), emotion="Neutral")
        for e in EMOTIONS:
            add("S5 without recitation: P2", m, shift_scen(CS5, m, e), emotion=e)
    if len(models) == 2 and "gpt-5.6-luna" in models and "claude-haiku-5-5" in models:
        diff = neutral_scen(C, "gpt-5.6-luna") - neutral_scen(C, "claude-haiku-5-5")
        add("S6 neutral DE: Luna - Haiku", "both", diff, emotion="Neutral")
    sec = pd.DataFrame(sec)
    sec["q_bh"] = np.nan
    for a, idx in sec.groupby("analysis").groups.items():
        if len(idx) > 1:
            sec.loc[idx, "q_bh"] = bh(sec.loc[idx, "p_raw"].to_numpy())
    sec["label"] = "exploratory"

    # S7 decision-rating agreement (descriptive)
    both = df[df.sell_valid.astype(bool) & df.rating_valid.astype(bool)]
    s7 = (both.groupby(["model_id", "prompt_arm"])
               .apply(lambda x: pd.Series(dict(
                   sell_with_rating_ge5=(x.loc[x.sell == 1, "sell_rating"] >= 5).mean(),
                   hold_with_rating_le3=(x.loc[x.sell == 0, "sell_rating"] <= 3).mean(),
                   n_sell=int((x.sell == 1).sum()), n_hold=int((x.sell == 0).sum()))), include_groups=False)
               .reset_index())

    # Cell-level counts for the dashboard filters (complete pairs; no response text)
    counts = (P.groupby(["model_id", "emotion", "background", "prompt_arm", "wording_id"])
                .agg(complete_pairs=("d", "size"), gain_sells=("gain", "sum"), loss_sells=("loss", "sum"))
                .reset_index())
    for c in ("complete_pairs", "gain_sells", "loss_sells"):
        counts[c] = counts[c].astype(int)

    rng = np.random.default_rng(SEED)
    has = df[df.decision_comment.notna()]
    picks = [rng.choice(x.index, size=min(10, len(x)), replace=False)
             for _, x in has.groupby("model_id")]
    sample = (has.loc[np.concatenate(picks) if picks else []]
                [["model_id", "persona_id", "scenario_id", "wording_id", "version", "decision_raw",
                  "sell_rating_raw", "mentions_theory", "breaks_character", "decision_comment"]])

    return dict(primary=prim, by_wording=pd.DataFrame(by_w), secondary=sec, s7=s7, validity=val,
                counts=counts, sample=sample, n_obs=len(df), n_pairs=len(P), models=models,
                valid_share=valid_share)


def _records(df: pd.DataFrame) -> list[dict]:
    return json.loads(df.to_json(orient="records", double_precision=6))


def forest(prim: pd.DataFrame, path: Path, title: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    models = sorted(prim.model_id.unique())
    colors = ["#2a6fbb", "#d1603d"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 5.5), width_ratios=[1, 2.4])
    for i, m in enumerate(models):
        r = prim[(prim.family == "P1") & (prim.model_id == m)].iloc[0]
        a1.errorbar(r.estimate, i, xerr=[[r.estimate - r.ci95_lo], [r.ci95_hi - r.estimate]],
                    fmt="D", color=colors[i % 2], capsize=4, label=m)
        q = prim[(prim.family == "P2") & (prim.model_id == m)].set_index("emotion").reindex(EMOTIONS)
        y = np.arange(len(EMOTIONS)) + (i - 0.5) * 0.3
        a2.errorbar(q.estimate, y, xerr=[q.estimate - q.ci95_lo, q.ci95_hi - q.estimate],
                    fmt="o", color=colors[i % 2], capsize=3, label=m)
        sig = (q.p_holm < ALPHA).to_numpy()  # Holm-significant shifts get a filled ring
        a2.scatter(q.estimate[sig], y[sig], s=110, facecolors="none", edgecolors=colors[i % 2])
    a1.axvline(0, color="grey", lw=0.8)
    a1.axvline(ODEAN_PP, color="black", ls="--", lw=1, label="Odean (1998) +5.0 pp")
    a1.set_yticks(range(len(models)), models)
    a1.set_ylim(-0.8, len(models) - 0.2)
    a1.set_xlabel("P1: neutral DE, gain sell - loss sell (pp)")
    a1.set_title("P1 · neutral baseline")
    a1.legend(fontsize=7, loc="lower left")
    a2.axvline(0, color="grey", lw=0.8)
    a2.set_yticks(range(len(EMOTIONS)), EMOTIONS)
    a2.invert_yaxis()
    a2.set_xlabel("P2: emotion DE - same-background neutral DE (pp)")
    a2.set_title("P2 · emotion shift, 95% bootstrap CI over scenarios (ring = Holm p < 0.05)")
    a2.legend(fontsize=7)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=130, metadata={"Software": None})
    plt.close(fig)


def fmt(df: pd.DataFrame, cols=None) -> str:
    d = df if cols is None else df[cols]
    return d.round(3).to_markdown(index=False)


def main(run_id: str) -> None:
    df = pd.read_csv(OUTPUTS / f"{run_id}_responses.csv")
    manifest_path = OUTPUTS / f"{run_id}_manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    is_test = bool(df["is_test"].iloc[0])
    res = analyze(df)
    pre = OUTPUTS / f"{run_id}_main"
    res["primary"].to_csv(f"{pre}_primary.csv", index=False)
    res["by_wording"].to_csv(f"{pre}_by_wording.csv", index=False)
    res["secondary"].to_csv(f"{pre}_secondary.csv", index=False)
    res["validity"].to_csv(f"{pre}_validity.csv", index=False)
    res["sample"].to_csv(f"{pre}_comment_sample.csv", index=False)
    tag = "SYNTHETIC DRY RUN" if is_test else "paid main study"
    forest(res["primary"], Path(f"{pre}_forest.png"), f"{run_id} ({tag}; {DEVIATION.split(' (')[0]})")

    prim = res["primary"]
    pcols = ["family", "model_id", "emotion", "predicted_sign", "estimate", "ci95_lo", "ci95_hi",
             "p_raw", "p_holm", "n_scenarios", "n_pairs", "wording_label", "arm_label",
             "claim_direction", "prediction_result"]
    lines = [f"# Main-study analysis: {run_id}", ""]
    if is_test:
        lines += ["**SYNTHETIC DRY RUN: EDSL test model with fixed answers. Not behavioral evidence.**", ""]
    lines += [f"Plan: {PLAN}. Started (UTC): {manifest.get('started_utc', 'n/a')}. "
              f"Observations: {res['n_obs']:,}; complete pairs: {res['n_pairs']:,}.", "",
              f"**Deviation:** {DEVIATION}", "",
              "DE = gain sell rate - loss sell rate, in pp, over complete gain/loss pairs. "
              "p = exact sign-flip test on scenario-level values; CI = percentile bootstrap over "
              "scenarios (B = 10,000, seed 331); Holm within P1 and within P2. Claim rule: "
              "Holm p < 0.05 and a robust sign across wordings.", "",
              "## Primary: P1 (neutral DE) and P2 (emotion minus neutral)", "", fmt(prim, pcols), "",
              f"Odean (1998) benchmark: +{ODEAN_PP:.1f} pp (descriptive comparison with P1 only).", "",
              "## Section 4: by wording and by arm", "", fmt(res["by_wording"]), "",
              "## Section 5: validity", "",
              "Model valid-decision shares: " + ", ".join(
                  f"{m} {v:.1%}" for m, v in res["valid_share"].items()) +
              f" (a model under {MODEL_FAIL:.0%} is not interpretable).", "",
              fmt(res["validity"]), "",
              "Recitation flags are regex screens (code/comment_flags.py). Read "
              f"`{run_id}_main_comment_sample.csv` (10 comments per model) by hand.", "",
              "## Section 6: exploratory (no family-wise control; BH q within each analysis)", "",
              fmt(res["secondary"]), "", "### S7 decision-rating agreement", "", fmt(res["s7"]), ""]
    Path(f"{pre}_report.md").write_text("\n".join(lines))

    payload = dict(run_id=run_id, is_test=is_test, source="synthetic_dry_run" if is_test else "paid_main_study",
                   analysis_plan=PLAN, started_utc=manifest.get("started_utc"), repeats=1,
                   deviation=DEVIATION, observations=res["n_obs"], complete_pairs=res["n_pairs"],
                   models=res["models"], odean_pp=ODEAN_PP,
                   model_valid_share={m: round(float(v), 6) for m, v in res["valid_share"].items()},
                   primary=_records(prim), by_wording=_records(res["by_wording"]),
                   secondary=_records(res["secondary"]), s7=_records(res["s7"]),
                   validity=_records(res["validity"]), cells=_records(res["counts"]),
                   cue_ablation=None)
    Path(f"{pre}_dashboard.json").write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    print(f"[main_analysis] {run_id}: {res['n_obs']} rows, {res['n_pairs']} pairs -> {pre.name}_*")


if __name__ == "__main__":
    main(sys.argv[1])
