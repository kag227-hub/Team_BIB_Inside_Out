"""Public dashboard. Reads aggregate exports in outputs/ only:
  outputs/public_main.json        main study (written by run_all.py from the paid main run)
  outputs/public_paid_pilot.json  October paid pilot
"""
import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Inside Out Silicon Investors", page_icon="📈", layout="wide")
OUT = Path(__file__).resolve().parents[1] / "outputs"
pilot = json.loads((OUT / "public_paid_pilot.json").read_text(encoding="utf-8"))
MAIN_PATH = OUT / "public_main.json"
main = json.loads(MAIN_PATH.read_text(encoding="utf-8")) if MAIN_PATH.exists() else None

cells = pd.DataFrame(pilot["cells"])
n = cells["complete_pairs"].where(cells["complete_pairs"] > 0)
cells["gain_sell_pct"] = 100 * cells["gain_sells"] / n
cells["loss_sell_pct"] = 100 * cells["loss_sells"] / n
cells["gap_pp"] = 100 * (cells["gain_sells"] - cells["loss_sells"]) / n
labels = {"model_id": "Model", "emotion": "Emotion", "prompt_arm": "Prompt arm",
          "complete_pairs": "Matched pairs", "gain_sells": "Gain sells", "loss_sells": "Loss sells",
          "gain_sell_pct": "Gain sell rate (%)", "loss_sell_pct": "Loss sell rate (%)",
          "gap_pp": "Gain minus loss (pp)"}
EMOTIONS = ["Joy", "Sadness", "Anger", "Fear", "Disgust", "Anxiety", "Envy", "Embarrassment"]


def pending():
    st.info("**Main study pending.** The main-study results appear here once the paid main run "
            "is committed and `python run_all.py` writes `outputs/public_main.json`. Until then, "
            "see the **Pilot (October)** pages.")


def main_banner():
    if main["is_test"]:
        st.error("SYNTHETIC DRY RUN: fixed test-model answers, not behavioral evidence.")
    st.caption(f"Run `{main['run_id']}` · started {main['started_utc']} (UTC) · {main['analysis_plan']} · "
               f"**Deviation:** {main['deviation']}")


# ------------------------------------------------------------------ shared pages

def intro():
    st.title("Inside Out Silicon Investors")
    st.subheader("Do simulated investors sell winners more often than losers?")
    st.write("LLM investor personas, each driven by one Inside Out emotion, decide whether to sell "
             "or hold a fictional stock after a gain or after an identical loss. The disposition "
             "effect (DE) is the gain sell rate minus the loss sell rate. Real investors in Odean "
             "(1998) show about **+5.0 pp**.")
    if main is None:
        pending()
        a, b, c = st.columns(3)
        a.metric("Pilot model responses", pilot["observations"])
        b.metric("Pilot matched pairs", int(cells["complete_pairs"].sum()))
        c.metric("Models", cells["model_id"].nunique())
        return
    main_banner()
    a, b, c, d = st.columns(4)
    a.metric("Model responses", f"{main['observations']:,}")
    b.metric("Matched gain/loss pairs", f"{main['complete_pairs']:,}")
    c.metric("Models", len(main["models"]))
    d.metric("Cue-ablation responses",
             f"{main['cue_ablation']['observations']:,}" if main.get("cue_ablation") else "pending")


def methodology():
    st.title("Methodology")
    st.markdown("""
- **Personas:** 8 emotions × 3 backgrounds (novice, mid-career, retiree) × 2 prompt arms
  (character name or plain emotion description), plus 3 background-matched neutral controls:
  51 persona prompts.
- **Scenarios:** 20 fictional companies. Each has a gain and a loss version that differ only
  in the sign of the return (5, 10 or 20%), shown in 3 wordings. Future prospects are stated to
  be the same as the market's.
- **Models:** GPT-5.6 Luna and Claude Haiku 5.5, analyzed separately. 1 repeat per cell.
- **P1:** neutral DE per model, compared descriptively with Odean's +5.0 pp.
- **P2:** emotion DE minus the same-background neutral DE, per model and emotion (16 tests).
- **Inference:** each estimate is reduced to 20 scenario-level values. p-values come from an exact
  sign-flip test, 95% intervals from a bootstrap over scenarios, and Holm adjusts within P1 and
  within P2. A direction is claimed only if it is Holm-significant **and** has the same sign in
  all three wordings.
- **Cue ablation:** switches off the "past price moves say nothing about its future" sentence
  and EDSL's "Do not break character" instruction in a 2 × 2.
- Invalid or refused answers are never coded as hold; incomplete pairs are counted and reported.

Frozen in `ANALYSIS_PLAN.md` before collection. This app reads aggregate files in `outputs/` only.
""")


# ------------------------------------------------------------------ main study

def ci_chart(df: pd.DataFrame, y: str, color: str, xtitle: str, ref: float | None = None):
    base = alt.Chart(df).encode(y=alt.Y(f"{y}:N", sort=None, title=None),
                                color=alt.Color(f"{color}:N", title=None),
                                yOffset=alt.YOffset(f"{color}:N"))
    bars = base.mark_rule(strokeWidth=2).encode(x=alt.X("ci95_lo:Q", title=xtitle), x2="ci95_hi:Q")
    pts = base.mark_point(filled=True, size=70).encode(
        x="estimate:Q", tooltip=[y, color, alt.Tooltip("estimate:Q", format=".1f"),
                                 alt.Tooltip("ci95_lo:Q", format=".1f"), alt.Tooltip("ci95_hi:Q", format=".1f"),
                                 alt.Tooltip("p_holm:Q", format=".3f")])
    layers = [alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color="grey").encode(x="x:Q"), bars, pts]
    if ref is not None:
        layers.append(alt.Chart(pd.DataFrame({"x": [ref], "label": ["Odean (1998) +5.0 pp"]}))
                      .mark_rule(strokeDash=[5, 4], color="black").encode(x="x:Q", tooltip="label:N"))
    return alt.layer(*layers).properties(height=alt.Step(26))


def main_results():
    st.title("Main study: results")
    if main is None:
        return pending()
    main_banner()
    prim = pd.DataFrame(main["primary"])
    prim["label"] = prim["model_id"]

    st.subheader("P1 · Do neutral investors show a disposition effect?")
    p1 = prim[prim.family == "P1"]
    st.altair_chart(ci_chart(p1, "label", "model_id", "Neutral DE, gain sell − loss sell (pp)", ref=main["odean_pp"]),
                    use_container_width=True)
    st.caption("Dashed line: Odean (1998), +5.0 pp (descriptive comparison).")
    st.dataframe(p1[["model_id", "estimate", "ci95_lo", "ci95_hi", "p_raw", "p_holm", "minus_odean_pp",
                     "wording_label", "n_scenarios", "n_pairs"]].round(3), hide_index=True)

    st.subheader("P2 · How does each emotion shift the effect (vs. the same-background neutral)?")
    p2 = prim[prim.family == "P2"].copy()
    order = p2.assign(emotion=pd.Categorical(p2.emotion, EMOTIONS)).sort_values("emotion")
    st.altair_chart(ci_chart(order.assign(emotion=order.emotion.astype(str)), "emotion", "model_id",
                             "Emotion DE − neutral DE (pp), 95% interval"), use_container_width=True)
    grid = p2.assign(cell=p2.apply(lambda r: f"{r.estimate:+.1f} [{r.ci95_lo:+.1f}, {r.ci95_hi:+.1f}]"
                                   + (" *" if r.p_holm < 0.05 else ""), axis=1))
    st.markdown("**Emotion × model grid** (pp, 95% interval; * = Holm p < 0.05)")
    st.dataframe(grid.pivot(index="emotion", columns="model_id", values="cell").reindex(EMOTIONS))
    st.dataframe(p2[["model_id", "emotion", "predicted_sign", "estimate", "p_raw", "p_holm", "wording_label",
                     "arm_label", "claim_direction", "prediction_result"]].round(3), hide_index=True)

    st.subheader("Sign across wordings and arms")
    bw = pd.DataFrame(main["by_wording"])
    lab = prim[["family", "model_id", "emotion", "wording_label", "arm_label"]]
    wide = bw.assign(val=bw.estimate.round(1)).pivot_table(
        index=["family", "model_id", "emotion"], columns="level", values="val").reset_index()
    st.dataframe(wide.merge(lab, on=["family", "model_id", "emotion"]), hide_index=True)
    st.caption("robust = every wording has the pooled sign; sign flip = one wording's interval is above 0 "
               "and another's below; otherwise unstable.")

    st.subheader("Cue ablation (S8, exploratory)")
    abl = main.get("cue_ablation")
    if not abl:
        st.info("Cue-ablation run pending.")
    else:
        t = pd.DataFrame(abl["rows"])
        st.caption(f"Run `{abl['run_id']}` · {abl['observations']:,} responses · DE (pp) in each cue cell")
        cellnames = {"DE_both_cues", "DE_no_past_moves", "DE_no_system_line", "DE_no_cues"}
        for (m, p), g in t[t.estimate.isin(cellnames)].groupby(["model_id", "persona_id"]):
            g = g.set_index("estimate")
            box = pd.DataFrame(
                {"system line on": [g.loc["DE_both_cues", "value_pp"], g.loc["DE_no_past_moves", "value_pp"]],
                 "system line off": [g.loc["DE_no_system_line", "value_pp"], g.loc["DE_no_cues", "value_pp"]]},
                index=["past-moves sentence on", "past-moves sentence off"]).round(1)
            st.markdown(f"**{m} · {p}**")
            st.dataframe(box)
        st.markdown("**Contrasts** (positive = larger DE without the cue; 95% bootstrap over scenarios)")
        st.dataframe(t[~t.estimate.isin(cellnames)].round(1), hide_index=True)

    st.subheader("Sample sizes and failures")
    v = pd.DataFrame(main["validity"])
    st.write("Valid-decision share by model: " + ", ".join(f"{m} {s:.1%}" for m, s in main["model_valid_share"].items())
             + " (a model under 80% is reported as not interpretable).")
    st.dataframe(v[["model_id", "emotion", "prompt_arm", "n_rows", "sell_valid_share", "complete_pairs",
                    "incomplete_pairs", "cell_warning", "bound_lo_pp", "bound_hi_pp",
                    "mentions_theory_share"]].round(3), hide_index=True)


def main_explore():
    st.title("Main study: explore")
    if main is None:
        return pending()
    main_banner()
    c = pd.DataFrame(main["cells"])
    cols = st.columns(5)
    view = c
    for box, col, name in zip(cols, ["model_id", "emotion", "prompt_arm", "background", "wording_id"],
                              ["Model", "Emotion", "Arm", "Background", "Wording"]):
        vals = sorted(c[col].unique())
        view = view[view[col].isin(box.multiselect(name, vals, default=vals, key=f"main_{col}"))]
    if view.empty:
        return st.info("No cells match those filters.")
    st.caption("Pooled counts over the selected cells (descriptive; the tested estimates are on the "
               "Results page). DE = gain sells − loss sells over complete pairs.")
    by = st.radio("Group by", ["emotion", "model_id", "prompt_arm", "background", "wording_id"], horizontal=True)
    keys = [by] if by == "model_id" else [by, "model_id"]
    g = view.groupby(keys)[["complete_pairs", "gain_sells", "loss_sells"]].sum().reset_index()
    g["gain_sell_pct"] = 100 * g.gain_sells / g.complete_pairs
    g["loss_sell_pct"] = 100 * g.loss_sells / g.complete_pairs
    g["DE_pp"] = g.gain_sell_pct - g.loss_sell_pct
    st.altair_chart(alt.Chart(g).mark_bar().encode(
        x=alt.X("DE_pp:Q", title="Gain sell − loss sell (pp)"), y=alt.Y(f"{by}:N", title=None),
        color="model_id:N", yOffset="model_id:N",
        tooltip=list(g.columns)).properties(height=alt.Step(22)), use_container_width=True)
    st.dataframe(g.round(1), hide_index=True)
    sec = pd.DataFrame(main["secondary"])
    with st.expander("Exploratory analyses S1–S6 (BH q-values; not family-wise controlled)"):
        pick = st.selectbox("Analysis", sorted(sec.analysis.unique()))
        st.dataframe(sec[sec.analysis == pick].dropna(axis=1, how="all").round(3), hide_index=True)
        st.markdown("**S7 decision–rating agreement**")
        st.dataframe(pd.DataFrame(main["s7"]).round(3), hide_index=True)


# ------------------------------------------------------------------ pilot (October)

def pilot_results():
    st.title("Pilot (October): results")
    st.info("Exploratory results from the October paid model pilot (108 responses, 3 pairs per cell). "
            "Not pooled with the main study.")
    st.caption("October 24, 2026 (ET). With three pairs per cell, one changed answer moves a sell rate "
               "by about 33 percentage points.")
    view = cells[list(labels)].round(1).rename(columns=labels)
    st.dataframe(view, hide_index=True)


def pilot_explore():
    st.title("Pilot (October): explore by model, emotion, and prompt arm")
    view = cells.copy()
    selectors = st.columns(3)
    for container, column in zip(selectors, ("model_id", "emotion", "prompt_arm")):
        values = sorted(cells[column].unique())
        chosen = container.multiselect(labels[column], values, default=values, key=f"pilot_{column}")
        view = view[view[column].isin(chosen)]
    if view.empty:
        st.info("No cells match those filters.")
        return
    chart = view.assign(cell=view["model_id"] + " / " + view["emotion"] + " / " + view["prompt_arm"])
    st.bar_chart(chart.set_index("cell")[["gain_sell_pct", "loss_sell_pct"]].rename(columns=labels),
                 horizontal=True, stack=False, x_label="Sell rate (%)", y_label="Pilot cell")
    st.dataframe(view[list(labels)].round(1).rename(columns=labels), hide_index=True)


st.navigation({
    "Overview": [st.Page(intro, title="Intro", default=True), st.Page(methodology, title="Methodology")],
    "Main study": [st.Page(main_results, title="Results", url_path="main_results"),
                   st.Page(main_explore, title="Explore", url_path="main_explore")],
    "Pilot (October)": [st.Page(pilot_results, title="Pilot (October): results", url_path="pilot_results"),
                        st.Page(pilot_explore, title="Pilot (October): explore", url_path="pilot_explore")],
}).run()
