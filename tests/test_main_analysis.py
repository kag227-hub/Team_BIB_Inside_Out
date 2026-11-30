"""Offline tests for code/main_analysis.py and the main design in code/poc_run.py (no API calls)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))

import main_analysis as ma  # noqa: E402

MODELS = ["claude-haiku-5-5", "gpt-5.6-luna"]


def synthetic(neutral_sell_scen=range(4), joy_sell_scen=range(10)) -> pd.DataFrame:
    """Full main design with a PLANTED effect.

    A pair has d = 1 (gain sell, loss hold) or d = 0 (hold both). Neutrals and every emotion
    except Joy have d = 1 in scenarios 0-3 only (DE = 4/20 = +20 pp, shift 0). Joy has d = 1 in
    scenarios 0-9 (DE = +50 pp), so its shift over the same-background neutral is +30 pp.
    """
    personas = pd.read_csv(ROOT / "inputs" / "personas.csv")
    scen = pd.read_csv(ROOT / "inputs" / "scenarios.csv")
    rows = []
    for m in MODELS:
        for p in personas.itertuples(index=False):
            hot = joy_sell_scen if p.emotion == "Joy" else neutral_sell_scen
            for k, s in enumerate(scen.itertuples(index=False)):
                for w in ["w1", "w2", "w3"]:
                    for version in ["gain", "loss"]:
                        sell = int(k in hot and version == "gain")
                        rows.append(dict(run_id="synthetic", is_test=True, persona_id=p.persona_id,
                                         emotion=p.emotion, background=p.background,
                                         prompt_arm=p.prompt_arm, is_control=p.is_control,
                                         scenario_id=s.scenario_id, wording_id=w, version=version,
                                         abs_return_pct=s.abs_return_pct, cue_past_moves=1,
                                         cue_system_line=1, model_id=m, repeat=0,
                                         decision_raw="Sell the position" if sell else "Hold the position",
                                         decision_comment="fine", sell_rating_raw=6 if sell else 2,
                                         sell=float(sell), sell_valid=True,
                                         sell_rating=6.0 if sell else 2.0, rating_valid=True))
    return pd.DataFrame(rows)


@pytest.fixture(scope="module")
def planted():
    return ma.analyze(synthetic())


def test_planted_effect_is_recovered(planted):
    prim = planted["primary"].set_index(["family", "model_id", "emotion"])
    for m in MODELS:
        assert prim.loc[("P1", m, "Neutral"), "estimate"] == pytest.approx(20.0)
        assert prim.loc[("P2", m, "Joy"), "estimate"] == pytest.approx(30.0)
        for e in ma.EMOTIONS:
            if e != "Joy":
                assert prim.loc[("P2", m, e), "estimate"] == pytest.approx(0.0)
        # 6 of 20 scenario-level values are +1, the rest 0: exact p = P(|sum| >= 6) under flips
        p = prim.loc[("P2", m, "Joy"), "p_raw"]
        assert p == pytest.approx(2 / 2 ** 6)
        # Holm over the 16 P2 tests: two Joy tests at 1/32, fourteen at p = 1 -> 16/32 = 0.5.
        # Six non-zero scenarios are not enough evidence once 16 tests are adjusted.
        assert prim.loc[("P2", m, "Joy"), "p_holm"] == pytest.approx(0.5)
        assert prim.loc[("P2", m, "Joy"), "prediction_result"] == "not detected"
        assert prim.loc[("P2", m, "Joy"), "wording_label"] == "robust"
        assert not bool(prim.loc[("P2", m, "Joy"), "claim_direction"])
        assert prim.loc[("P2", m, "Fear"), "prediction_result"] == "not detected"
    assert len(prim) == 18  # 2 P1 + 16 P2
    # Holm runs within each family: P1 has 2 tests
    p1 = planted["primary"].query("family == 'P1'")
    assert np.allclose(p1.p_holm, np.minimum(1, 2 * p1.p_raw.min()))


def test_strong_planted_shift_is_a_hit_and_a_claim():
    # Joy sells every gain in all 20 scenarios: shift = (20 - 4) / 20 = +80 pp, 16 positive
    # scenario values -> raw p = 2 / 2^16, Holm-significant, robust across wordings.
    prim = ma.analyze(synthetic(joy_sell_scen=range(20)))["primary"].set_index(["family", "model_id", "emotion"])
    for m in MODELS:
        r = prim.loc[("P2", m, "Joy")]
        assert r.estimate == pytest.approx(80.0) and r.p_raw == pytest.approx(2 / 2 ** 16)
        assert r.p_holm < 0.05 and r.prediction_result == "hit" and bool(r.claim_direction)
        assert prim.loc[("P2", m, "Disgust"), "prediction_result"] == "not detected"


def test_rating_gap_and_by_wording(planted):
    sec = planted["secondary"]
    s2 = sec[(sec.analysis == "S2 rating gap: P1")]
    assert np.allclose(s2.estimate, 4 * 4 / 20)  # rating 6 vs 2 in 4 of 20 scenarios
    bw = planted["by_wording"]
    joy = bw[(bw.emotion == "Joy") & (bw.split == "wording")]
    assert len(joy) == 6 and np.allclose(joy.estimate, 30.0)
    assert set(sec.label) == {"exploratory"}


def test_sign_flip_exact_small_cases():
    # [1, 1, 1]: 8 patterns, |sum| in {3, 1, 1, 1, 1, 1, 1, 3}; |sum| >= 3 in 2 of 8
    assert ma.sign_flip_p([1, 1, 1]) == pytest.approx(0.25)
    # [1, 2]: sums 3, -1, 1, -3 -> 2 of 4
    assert ma.sign_flip_p([1, 2]) == pytest.approx(0.5)
    assert ma.sign_flip_p([0, 0, 0]) == 1.0
    # 20 values all positive: only the identity and its mirror reach |sum| -> 2 / 2^20
    assert ma.sign_flip_p(np.ones(20)) == pytest.approx(2 / 2 ** 20)


def test_holm_and_bh():
    assert np.allclose(ma.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])
    assert np.allclose(ma.holm([0.5, np.nan, 0.01]), [0.5, np.nan, 0.02], equal_nan=True)
    assert np.allclose(ma.bh([0.01, 0.04, 0.03]), [0.03, 0.04, 0.04])


def test_sign_label_rule():
    part = lambda e, lo, hi: dict(estimate=e, ci95_lo=lo, ci95_hi=hi)
    assert ma.sign_label(5, [part(4, -1, 9), part(6, 1, 11), part(2, -3, 7)]) == "robust"
    assert ma.sign_label(5, [part(4, -1, 9), part(-1, -6, 4), part(2, -3, 7)]) == "unstable"
    assert ma.sign_label(5, [part(8, 2, 14), part(-6, -11, -1), part(2, -3, 7)]) == "sign flip"


def test_invalid_answers_never_become_hold():
    df = synthetic()
    base = ma.analyze(df)
    # Make a loss answer invalid in a pair where the gain answer is Sell. If the invalid answer
    # were coded as hold, the pair would still count with d = 1.
    hit = (df.persona_id == "neutral_mid") & (df.scenario_id == "m01") & (df.wording_id == "w1") \
        & (df.model_id == MODELS[0]) & (df.version == "loss")
    df.loc[hit, ["decision_raw", "sell", "sell_valid"]] = ["I'd rather not say", np.nan, False]
    res = ma.analyze(df)
    assert res["n_pairs"] == base["n_pairs"] - 1
    pairs = ma.make_pairs(ma.add_flags(df))
    gone = pairs[(pairs.persona_id == "neutral_mid") & (pairs.scenario_id == "m01")
                 & (pairs.wording_id == "w1") & (pairs.model_id == MODELS[0])]
    assert gone.empty
    v = res["validity"].set_index(["model_id", "emotion", "prompt_arm"])
    assert v.loc[(MODELS[0], "Neutral", "control"), "incomplete_pairs"] == 1


def test_model_failure_rule_drops_model_from_holm():
    df = synthetic()
    bad = df.model_id == MODELS[1]
    drop = df[bad].sample(frac=0.25, random_state=0).index
    df.loc[drop, ["sell", "sell_valid"]] = [np.nan, False]
    prim = ma.analyze(df)["primary"]
    failed = prim[prim.model_id == MODELS[1]]
    assert (~failed.model_interpretable).all() and failed.p_holm.isna().all()
    assert (failed.prediction_result == "not interpretable (<80% valid)").all()


def test_cell_warning_bounds_bracket_estimate():
    df = synthetic()
    hit = (df.emotion == "Fear") & (df.model_id == MODELS[0]) & (df.version == "gain") \
        & df.scenario_id.isin(["m05", "m06", "m07"])
    df.loc[hit, ["sell", "sell_valid"]] = [np.nan, False]
    res = ma.analyze(df)
    v = res["validity"].drop_duplicates(["model_id", "emotion"]).set_index(["model_id", "emotion"])
    row = v.loc[(MODELS[0], "Fear")]
    assert bool(row.cell_warning)
    est = res["primary"].set_index(["family", "model_id", "emotion"]).loc[("P2", MODELS[0], "Fear"), "estimate"]
    assert row.bound_lo_pp <= est <= row.bound_hi_pp


def test_main_design_pairs_differ_only_in_sign_all_wordings():
    import poc_run
    personas, rows, cue_levels, _ = poc_run.load_design("main", ablation=False)
    d = pd.DataFrame(rows)
    assert set(d.wording_id) == {"w1", "w2", "w3"} and len(personas) == 51
    assert len(personas) * len(d) * 2 == 12_240
    for (s, w, c), g in d.groupby(["scenario_id", "wording_id", "cue_past_moves"]):
        g = g.set_index("version")
        ret = int(g.loc["gain", "abs_return_pct"])
        a = g.loc["gain", "scenario_text"].replace(f"+{ret}%", "<RET>")
        b = g.loc["loss", "scenario_text"].replace(f"-{ret}%", "<RET>")
        assert a == b and "<RET>" in a, (s, w)
        assert g.loc["gain", "decision_options"] == g.loc["loss", "decision_options"]
    w1 = poc_run.SCENARIO_TEMPLATE
    assert (pd.read_csv(ROOT / "inputs" / "wordings.csv").set_index("wording_id").template["w1"] == w1)
    # balanced option order: half of the 60 scenario x wording blocks show Sell first
    first = d[d.version == "gain"].decision_options.map(lambda o: o[0] == poc_run.SELL)
    assert first.sum() == 30 and len(first) == 60


def test_main_ablation_design_matches_main_w1():
    import poc_run
    _, main_rows, _, _ = poc_run.load_design("main", ablation=False)
    personas, rows, cue_levels, _ = poc_run.load_design("main", ablation=True)
    d = pd.DataFrame(rows)
    assert set(d.wording_id) == {"w1"} and set(personas.persona_id) == {"neutral_mid", "embarrassment_mid_desc"}
    assert len(personas) * len(cue_levels) * len(d) * 2 == 640
    main = pd.DataFrame(main_rows).query("wording_id == 'w1'").set_index(["scenario_id", "version"])
    both = d[d.cue_past_moves == 1].set_index(["scenario_id", "version"])
    assert (both.scenario_text == main.scenario_text.reindex(both.index)).all()
    assert (both.decision_options == main.decision_options.reindex(both.index)).all()
