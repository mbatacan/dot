from pathlib import Path

import checks
import numpy as np
import pandas as pd
import pytest
from stat_test import anova, correlate, distribution, groups, models


def _section(report, name_start: str) -> pd.DataFrame:
    return next(t for n, t in report.sections if n.startswith(name_start))


def _two_groups(a: np.ndarray, b: np.ndarray) -> pd.DataFrame:
    return pd.DataFrame({"y": np.r_[a, b], "g": ["a"] * len(a) + ["b"] * len(b)})


# ---- checks


def test_normality_passes_normal_and_fails_lognormal():
    rng = np.random.default_rng(0)
    assert checks.normality(rng.normal(size=300))["normal"]
    assert not checks.normality(rng.lognormal(size=300))["normal"]


def test_holm_matches_hand_computed():
    # sorted p: 0.01, 0.04, 0.03 -> (3*0.01, 2*0.03, 1*0.04) = 0.03, 0.06, 0.06
    assert checks.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])


def test_independence_flags_repeated_ids():
    df = pd.DataFrame({"id": [1, 1, 2, 3], "g": ["a", "b", "a", "b"]})
    flags = checks.independence_flags(df, "id", "g")
    assert len(flags) == 2


# ---- groups


def test_identical_distributions_not_significant(tmp_path):
    rng = np.random.default_rng(1)
    df = _two_groups(rng.lognormal(size=100), rng.lognormal(size=100))
    test = _section(groups(df, "y", "g", None, 0.05, "never", tmp_path), "Test")
    assert test["p"].iloc[0] > 0.05


def test_shifted_skewed_uses_mann_whitney_with_correct_sign(tmp_path):
    rng = np.random.default_rng(2)
    df = _two_groups(rng.lognormal(1.0, 0.5, 120), rng.lognormal(0.0, 0.5, 120))
    test = _section(groups(df, "y", "g", None, 0.05, "never", tmp_path), "Test")
    assert test["test"].iloc[0] == "mann_whitney_u"
    assert test["p"].iloc[0] < 0.05
    assert test["effect"].iloc[0] > 0  # group a tends to be larger


def test_auto_uses_welch_on_normal_but_stays_nonparametric_on_skewed(tmp_path):
    rng = np.random.default_rng(3)
    normal = _two_groups(rng.normal(0, 1, 80), rng.normal(0.8, 1, 80))
    skewed = _two_groups(rng.lognormal(0, 1, 200), rng.lognormal(0.5, 1, 200))
    t1 = _section(groups(normal, "y", "g", None, 0.05, "auto", tmp_path), "Test")
    t2 = _section(groups(skewed, "y", "g", None, 0.05, "auto", tmp_path), "Test")
    assert t1["test"].iloc[0] == "welch_t"
    assert t2["test"].iloc[0] == "mann_whitney_u"


def test_three_groups_kruskal_with_holm_pairwise(tmp_path):
    rng = np.random.default_rng(4)
    df = pd.DataFrame(
        {
            "y": np.r_[
                rng.lognormal(0, 0.5, 60), rng.lognormal(0, 0.5, 60), rng.lognormal(1, 0.5, 60)
            ],
            "g": ["a"] * 60 + ["b"] * 60 + ["c"] * 60,
        }
    )
    report = groups(df, "y", "g", None, 0.05, "never", tmp_path)
    assert _section(report, "Omnibus")["test"].iloc[0] == "kruskal_wallis"
    pw = _section(report, "Pairwise")
    assert (pw["p_adj"] >= pw["p"]).all()
    sig = dict(zip(pw["comparison"], pw["significant"], strict=True))
    assert not sig["a vs b"] and sig["a vs c"] and sig["b vs c"]


def test_auto_three_normal_groups_picks_anova_or_alexander_govern(tmp_path):
    rng = np.random.default_rng(11)
    equal = pd.DataFrame(
        {"y": np.r_[rng.normal(0, 1, 60), rng.normal(0, 1, 60), rng.normal(1, 1, 60)]}
    )
    equal["g"] = ["a"] * 60 + ["b"] * 60 + ["c"] * 60
    unequal = equal.copy()
    unequal["y"] = np.r_[rng.normal(0, 0.3, 60), rng.normal(0, 3, 60), rng.normal(2, 6, 60)]
    t_eq = _section(groups(equal, "y", "g", None, 0.05, "auto", tmp_path), "Omnibus")
    t_uneq = _section(groups(unequal, "y", "g", None, 0.05, "auto", tmp_path), "Omnibus")
    assert t_eq["test"].iloc[0] == "one_way_anova"
    assert t_uneq["test"].iloc[0] == "alexander_govern"


def test_paired_uses_wilcoxon(tmp_path):
    rng = np.random.default_rng(5)
    before = rng.lognormal(0, 1, 40)
    df = pd.DataFrame(
        {
            "id": list(range(40)) * 2,
            "t": ["pre"] * 40 + ["post"] * 40,
            "y": np.r_[before, before * 1.5],
        }
    )
    test = _section(groups(df, "y", "t", "id", 0.05, "never", tmp_path), "Test")
    assert test["test"].iloc[0] == "wilcoxon_signed_rank"
    assert test["p"].iloc[0] < 0.05


def test_sparse_two_by_two_uses_fisher(tmp_path):
    df = pd.DataFrame({"g": ["a"] * 6 + ["b"] * 6, "y": ["x"] * 5 + ["z"] + ["x"] + ["z"] * 5})
    test = _section(groups(df, "y", "g", None, 0.05, "never", tmp_path), "Test")
    assert test["test"].iloc[0] == "fisher_exact"


def test_zero_one_value_is_tested_as_a_proportion_with_rates(tmp_path):
    rng = np.random.default_rng(0)
    g = np.repeat(["a", "b"], 500)
    y = np.concatenate([rng.random(500) < 0.1, rng.random(500) < 0.3]).astype(int)
    report = groups(pd.DataFrame({"g": g, "y": y}), "y", "g", None, 0.05, "never", tmp_path)
    assert _section(report, "Test")["test"].iloc[0] == "chi2"
    rates = _section(report, "Rate of 1 per group")
    assert rates["rate"].round(1).tolist() == [0.1, 0.3]
    assert any("0/1" in n for n in report.notes)


def test_small_group_raises(tmp_path):
    df = _two_groups(np.array([1.0, 2.0]), np.arange(10.0))
    with pytest.raises(ValueError, match="fewer than"):
        groups(df, "y", "g", None, 0.05, "never", tmp_path)


def test_missing_column_raises(tmp_path):
    with pytest.raises(ValueError, match="not found"):
        groups(pd.DataFrame({"y": [1.0]}), "y", "g", None, 0.05, "never", tmp_path)


# ---- anova


def _factorial(interaction: bool, seed: int = 6) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for a in ("lo", "hi"):
        for b in ("x", "z"):
            mu = (2.0 if (a == "hi" and b == "z" and interaction) else 0.0) + (a == "hi")
            rows += [(a, b, v) for v in rng.normal(mu, 1, 40)]
    return pd.DataFrame(rows, columns=["a", "b", "y"])


def test_anova_detects_planted_interaction_and_writes_plots(tmp_path):
    report = anova(_factorial(True), "y", ["a", "b"], None, 0.05, "auto", tmp_path)
    table = _section(report, "ANOVA")
    inter = table[table["term"] == "a x b"]
    assert inter["significant"].iloc[0]
    assert all(Path(p).exists() for p in report.plots)


def test_anova_handles_hostile_column_names_without_evaluating_them(tmp_path):
    df = _factorial(True).rename(columns={"a": 'a")+__import__("os").getcwd()+Q("', "b": "b c"})
    hostile = df.columns[0]
    report = anova(df, "y", [hostile, "b c"], None, 0.05, "auto", tmp_path)
    terms = _section(report, "ANOVA")["term"].tolist()
    assert terms == [hostile, "b c", f"{hostile} x b c"]


def test_anova_falls_back_to_kruskal_on_skewed_data(tmp_path):
    df = _factorial(False)
    df["y"] = np.exp(df["y"] * 1.5)
    report = anova(df, "y", ["a", "b"], None, 0.05, "auto", tmp_path)
    assert any(n.startswith("Kruskal") for n, _ in report.sections)


# ---- correlate


def test_monotone_nonlinear_gets_high_spearman_and_independent_is_null(tmp_path):
    rng = np.random.default_rng(7)
    x = rng.uniform(0, 5, 200)
    df = pd.DataFrame({"x": x, "y": np.exp(x), "noise": rng.normal(size=200)})
    report = correlate(df, ["x", "noise"], "y", 0.05, "never", tmp_path)
    res = _section(report, "Results").set_index("x")
    assert res.loc["x", "test"] == "spearman"
    assert res.loc["x", "effect"] > 0.95
    assert not res.loc["noise", "significant"]


def test_correlate_mixed_types(tmp_path):
    rng = np.random.default_rng(8)
    cat = rng.choice(["a", "b", "c"], 150)
    df = pd.DataFrame({"cat": cat, "num": rng.normal(size=150) + (cat == "c") * 2})
    res = _section(correlate(df, ["cat"], "num", 0.05, "never", tmp_path), "Results")
    assert res["test"].iloc[0] == "kruskal_wallis"
    assert res["significant"].iloc[0]


# ---- distribution


def test_distribution_prefers_lognormal_for_lognormal_data(tmp_path):
    rng = np.random.default_rng(9)
    df = pd.DataFrame({"v": rng.lognormal(0, 0.8, 500)})
    report = distribution(df, ["v"], ["norm", "lognorm"], 0.05, tmp_path)
    fits = _section(report, "Fitted").set_index("family")
    assert fits.loc["lognorm", "aic"] < fits.loc["norm", "aic"]
    assert all(Path(p).exists() for p in report.plots)


# ---- models


def test_clearly_better_model_is_significant_on_folds(tmp_path):
    rng = np.random.default_rng(10)
    base = rng.normal(0.7, 0.02, 12)
    scores = pd.DataFrame({"base": base, "better": base + 0.05 + rng.normal(0, 0.005, 12)})
    res = _section(models(scores, None, "y_true", 0.05, "never", None, tmp_path), "Pairwise")
    assert res["significant"].iloc[0]
    assert res["effect"].iloc[0] < 0  # base - better


def test_wilcoxon_floor_note_with_five_folds(tmp_path):
    scores = pd.DataFrame({"a": [0.7, 0.71, 0.72, 0.73, 0.74], "b": [0.6, 0.61, 0.62, 0.63, 0.64]})
    report = models(scores, None, "y_true", 0.05, "never", None, tmp_path)
    assert any("cannot reach" in n for n in report.notes)


def test_auto_without_ratio_raises(tmp_path):
    scores = pd.DataFrame({"a": [0.7, 0.71, 0.72, 0.73], "b": [0.6, 0.62, 0.61, 0.63]})
    with pytest.raises(ValueError, match="test-train-ratio"):
        models(scores, None, "y_true", 0.05, "auto", None, tmp_path)


def test_mcnemar_on_known_disagreement(tmp_path):
    n = 100
    truth = np.ones(n, dtype=int)
    a = truth.copy()
    b = truth.copy()
    b[:20] = 0  # b wrong on 20 rows where a is right; no rows where only a is wrong
    preds = pd.DataFrame({"y_true": truth, "a": a, "b": b})
    res = _section(models(None, preds, "y_true", 0.05, "never", None, tmp_path), "McNemar")
    assert res["discordant"].iloc[0] == 20
    assert res["p"].iloc[0] == pytest.approx(2 * 0.5**20)
    assert res["effect"].iloc[0] == pytest.approx(0.2)


# ---- missing values are never dropped silently


def _has_missing_note(report) -> bool:
    return any("Excluded" in n and "missing" in n for n in report.notes)


def test_groups_notes_excluded_missing_rows(tmp_path):
    rng = np.random.default_rng(20)
    df = _two_groups(rng.normal(size=60), rng.normal(size=60))
    df.loc[:4, "y"] = np.nan
    report = groups(df, "y", "g", None, 0.05, "never", tmp_path)
    assert any("Excluded 5 of 120" in n and "y=5" in n for n in report.notes)


def test_groups_without_missing_adds_no_note(tmp_path):
    rng = np.random.default_rng(21)
    df = _two_groups(rng.normal(size=60), rng.normal(size=60))
    assert not _has_missing_note(groups(df, "y", "g", None, 0.05, "never", tmp_path))


def test_anova_notes_excluded_missing_rows(tmp_path):
    df = _factorial(False)
    df.loc[0, "y"] = np.nan
    assert _has_missing_note(anova(df, "y", ["a", "b"], None, 0.05, "never", tmp_path))


def test_correlate_notes_pairwise_deletion(tmp_path):
    rng = np.random.default_rng(22)
    df = pd.DataFrame({"x": rng.normal(size=100), "y": rng.normal(size=100)})
    df.loc[:9, "x"] = np.nan
    report = correlate(df, ["x"], "y", 0.05, "never", tmp_path)
    assert any("Pairwise deletion" in n and "x~y" in n for n in report.notes)


def test_distribution_notes_missing_values(tmp_path):
    rng = np.random.default_rng(23)
    df = pd.DataFrame({"x": rng.normal(size=100)})
    df.loc[:2, "x"] = np.nan
    assert _has_missing_note(distribution(df, ["x"], [], 0.05, tmp_path))


def test_models_notes_missing_fold_scores(tmp_path):
    rng = np.random.default_rng(24)
    base = rng.normal(0.7, 0.02, 12)
    scores = pd.DataFrame({"base": base, "better": base + 0.05})
    scores.loc[0, "better"] = np.nan
    report = models(scores, None, "y_true", 0.05, "never", None, tmp_path)
    assert any("folds with a missing value" in n for n in report.notes)
