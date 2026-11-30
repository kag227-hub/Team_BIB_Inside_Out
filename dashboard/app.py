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


MODEL_NAMES = {"claude-haiku-5-5": "Claude Haiku 5.5", "gpt-5.6-luna": "GPT-5.6 Luna"}
ARM_NAMES = {"character_name": "Character name (\"You are Joy\")",
             "emotion_description": "Emotion description (no film name)",
             "control": "Neutral control (no emotion)"}
BG_NAMES = {"novice": "Novice investor", "mid_career": "Mid-career saver", "retiree": "Retiree"}
WORDING_NAMES = {"w1": "Wording 1 (baseline)", "w2": "Wording 2", "w3": "Wording 3"}
GROUP_NAMES = {"emotion": "Emotion", "model_id": "Model", "prompt_arm": "How the emotion was given",
               "background": "Investor background", "wording_id": "Scenario wording"}
PRETTY = {"model_id": MODEL_NAMES, "prompt_arm": ARM_NAMES, "background": BG_NAMES, "wording_id": WORDING_NAMES}
SECONDARY_HELP = {
    "S1": "Does it matter how the emotion is given? Gap with the character name minus gap with the "
          "emotion description, for each emotion and model.",
    "S2": "Same comparisons as the Results page, but using the 1–7 sell rating instead of the "
          "sell/hold decision.",
    "S3": "Change vs. the neutral investor, calculated separately for novices, mid-career savers and retirees.",
    "S4": "Gap split by how big the price move was (5%, 10% or 20%).",
    "S5": "Results page estimates redone after dropping answers that quoted finance theory "
          "(e.g. naming the disposition effect).",
    "S6": "Neutral-investor gap for GPT-5.6 Luna minus that for Claude Haiku 5.5.",
}


def _pretty(col: str, val):
    return PRETTY.get(col, {}).get(val, val)


def _meaning(gap: float) -> str:
    if abs(gap) < 5:
        return "No real difference"
    return "Sells winners more (human-like)" if gap > 0 else "Sells losers more (reverse)"


def _habit(gain: float, loss: float) -> str:
    if gain >= 80 and loss >= 80:
        return "Nearly always sells"
    if gain <= 20 and loss <= 20:
        return "Nearly always holds"
    return ""


def _shift_meaning(shift: float) -> str:
    if abs(shift) < 5:
        return "About the same as neutral"
    if shift > 0:
        return "More human-like than neutral"
    return "Less human-like than neutral"


def main_explore():
    st.title("Main study: explore")
    if main is None:
        return pending()
    main_banner()

    st.info(
        "**How to read this page**\n\n"
        "Every investor saw each stock twice: once when it was **up** (a winner) and once when "
        "it was **down** (a loser). Each time, it chose to **sell** or **hold**.\n\n"
        "- **Sold the winner (%)**: how often it sold when the stock was up.\n"
        "- **Sold the loser (%)**: how often it sold when the stock was down.\n"
        "- **Gap** = sold the winner − sold the loser, in percentage points (pp).\n\n"
        "**Gap above 0** → sells winners more. Real investors do this (about **+5 pp**; Odean, 1998). "
        "This is the *disposition effect*.  \n"
        "**Gap below 0** → sells losers more, the opposite of real investors."
    )

    c = pd.DataFrame(main["cells"])
    st.markdown("#### 1. Choose what to include")
    filters = st.expander("Filters (everything is included by default)")
    cols = filters.columns(5)
    view = c
    for box, col in zip(cols, ["model_id", "emotion", "prompt_arm", "background", "wording_id"]):
        vals = sorted(c[col].unique())
        keep = box.multiselect(GROUP_NAMES[col], vals, default=vals, key=f"main_{col}",
                               format_func=lambda v, col=col: _pretty(col, v))
        view = view[view[col].isin(keep)]
    if view.empty:
        return st.info("No cells match those filters.")

    st.markdown("#### 2. Choose how to compare")
    left, right = st.columns([3, 2])
    by = left.radio("Compare by", list(GROUP_NAMES), horizontal=True, format_func=GROUP_NAMES.get)
    mode = right.radio("Show", ["Gap", "Change vs. neutral investor"], horizontal=True,
                       help="Change vs. neutral = this group's gap minus the gap of a neutral (no-emotion) "
                            "investor with the same model, background and wording. This matches the "
                            "emotion results on the Results page.")
    shift = mode != "Gap"
    if shift:
        view = view[view.emotion != "Neutral"]
        if view.empty:
            return st.info("Select at least one emotion other than Neutral to compare with the neutral investor.")

    keys = [by] if by == "model_id" else [by, "model_id"]
    agg = ["complete_pairs", "gain_sells", "loss_sells"]
    g = view.groupby(keys)[agg].sum().reset_index()
    g["gain_pct"] = 100 * g.gain_sells / g.complete_pairs
    g["loss_pct"] = 100 * g.loss_sells / g.complete_pairs
    g["gap"] = g.gain_pct - g.loss_pct

    if shift:
        match = ["model_id", "background", "wording_id"]
        neu = c[c.emotion == "Neutral"][match + agg].rename(columns={a: f"n_{a}" for a in agg})
        e = view.merge(neu, on=match)
        h = e.groupby(keys)[[f"n_{a}" for a in agg]].sum().reset_index()
        h["neutral_gap"] = 100 * (h.n_gain_sells - h.n_loss_sells) / h.n_complete_pairs
        g = g.merge(h[keys + ["neutral_gap"]], on=keys)
        g["shift"] = g.gap - g.neutral_gap

    g["Model"] = g.model_id.map(MODEL_NAMES)
    g["Group"] = g[by].map(lambda v: _pretty(by, v))
    if by == "emotion":
        order = [x for x in ["Neutral"] + EMOTIONS if x in set(g.Group)]
    else:
        order = sorted(g.Group.unique())
    value = "shift" if shift else "gap"

    st.markdown("#### 3. Results")
    if shift:
        xtitle = "← moves toward selling losers · change vs. neutral (pp) · moves toward selling winners →"
    else:
        xtitle = "← sells losers more · gap (pp) · sells winners more →"
    bars = alt.Chart(g).mark_bar().encode(
        x=alt.X(f"{value}:Q", title=xtitle),
        y=alt.Y("Group:N", title=None, sort=order),
        color=alt.Color("Model:N", legend=alt.Legend(orient="top", title=None)),
        yOffset="Model:N",
        tooltip=[alt.Tooltip("Group:N", title=GROUP_NAMES[by]), "Model:N",
                 alt.Tooltip("gain_pct:Q", title="Sold the winner (%)", format=".0f"),
                 alt.Tooltip("loss_pct:Q", title="Sold the loser (%)", format=".0f"),
                 alt.Tooltip("gap:Q", title="Gap (pp)", format="+.1f")]
                + ([alt.Tooltip("shift:Q", title="Change vs. neutral (pp)", format="+.1f")] if shift else []),
    )
    zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color="gray").encode(x="x:Q")
    layers = [bars, zero]
    if not shift:
        layers.append(alt.Chart(pd.DataFrame({"x": [main["odean_pp"]]}))
                      .mark_rule(strokeDash=[4, 4], color="black").encode(x="x:Q"))
    st.altair_chart(alt.layer(*layers).properties(height=alt.Step(22)), width="stretch")
    st.caption("Gray line: 0 (no difference)."
               + ("" if shift else " Dashed line: real investors, +5 pp (Odean, 1998)."))

    g = g.set_index("Group").loc[order].reset_index()
    if shift:
        g["What it means"] = g["shift"].map(_shift_meaning)
    else:
        g["What it means"] = g.gap.map(_meaning)
    first = g.iloc[0]
    if shift:
        example = (f"**Example:** {first.Model}, {first.Group}: gap {first.gap:+.0f} pp vs. "
                   f"{first.neutral_gap:+.0f} pp for the matching neutral investor, a change of "
                   f"{first['shift']:+.0f} pp.")
    else:
        example = (f"**Example:** {first.Model}, {first.Group}: sold the winner {first.gain_pct:.0f}% of the "
                   f"time and the loser {first.loss_pct:.0f}% of the time, a gap of {first.gap:+.0f} pp.")
    st.markdown(example)

    table = {"Group": GROUP_NAMES[by], "Model": "Model", "gain_pct": "Sold winner (%)",
             "loss_pct": "Sold loser (%)", "gap": "Gap (pp)"}
    if shift:
        del table["gain_pct"], table["loss_pct"]
        table.update({"neutral_gap": "Neutral gap (pp)", "shift": "Change vs. neutral (pp)"})
    table["What it means"] = "What it means"
    if not shift:
        g["Note"] = [_habit(a, b) for a, b in zip(g.gain_pct, g.loss_pct)]
        table["Note"] = "Note"
    show = g[list(table)].rename(columns=table)
    if by == "model_id":
        show = show.drop(columns=GROUP_NAMES[by])
    px = {GROUP_NAMES[by]: 110, "Model": 115, "Sold winner (%)": 100, "Sold loser (%)": 95,
          "Gap (pp)": 70, "Neutral gap (pp)": 115, "Change vs. neutral (pp)": 160}
    widths = {col: st.column_config.Column(width=w) for col, w in px.items() if col in show.columns}
    st.dataframe(show.round(1), hide_index=True, width="stretch", column_config=widths)

    st.warning("These are simple averages for exploring the data, with no confidence intervals or "
               "significance tests. For conclusions, use the **Results** page.")

    sec = pd.DataFrame(main["secondary"])
    with st.expander("Extra analyses S1–S7 (exploratory; for the technical appendix)"):
        st.caption("estimate = size in pp; ci95_lo / ci95_hi = 95% range; q_bh = adjusted p-value "
                   "(below 0.05 suggests a real difference, but these were not planned as main tests).")
        pick = st.selectbox("Analysis", sorted(sec.analysis.unique()))
        st.markdown(SECONDARY_HELP.get(pick.split()[0], ""))
        st.dataframe(sec[sec.analysis == pick].dropna(axis=1, how="all").round(3), hide_index=True)
        st.markdown("**S7 · Do the decision and the 1–7 rating agree?** Share of *sell* decisions with a "
                    "sell rating of 5 or more, and share of *hold* decisions with a rating of 3 or less. "
                    "Low numbers mean the model's decision and its rating disagree.")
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
