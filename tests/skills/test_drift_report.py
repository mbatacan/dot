import numpy as np
import pandas as pd
from drift_report import categorical_psi, drift_report, numeric_psi, severity


def test_numeric_psi_identical_is_near_zero():
    s = pd.Series(np.random.default_rng(0).normal(size=2000))
    assert numeric_psi(s, s) < 0.01


def test_numeric_psi_shifted_is_high():
    rng = np.random.default_rng(0)
    ref = pd.Series(rng.normal(0, 1, 2000))
    cur = pd.Series(rng.normal(2, 1, 2000))
    assert numeric_psi(ref, cur) > 0.25


def test_categorical_psi_flags_shift():
    ref = pd.Series(["a"] * 80 + ["b"] * 20)
    cur = pd.Series(["a"] * 20 + ["b"] * 80)
    assert categorical_psi(ref, cur) > 0.25


def test_severity_thresholds():
    assert severity(0.05) == "ok"
    assert severity(0.15) == "moderate"
    assert severity(0.30) == "high"


def test_drift_report_flags_unseen_category_and_null_delta():
    ref = pd.DataFrame({"x": [1.0, 2.0, 3.0, 4.0] * 50, "c": ["a", "b"] * 100})
    cur = pd.DataFrame({"x": [1.0, 2.0, 3.0, None] * 50, "c": ["a", "z"] * 100})
    report = drift_report(ref, cur).set_index("column")
    assert report.loc["x", "null_delta"] > 0.2
    assert report.loc["c", "unseen_categories"] == ["z"]


def test_drift_report_only_compares_shared_columns():
    ref = pd.DataFrame({"x": [1.0, 2.0, 3.0] * 10, "only_ref": [1] * 30})
    cur = pd.DataFrame({"x": [1.0, 2.0, 3.0] * 10})
    assert list(drift_report(ref, cur)["column"]) == ["x"]


def test_chi2_flags_shifted_categorical_only():
    from drift_report import chi2_pvalue

    ref = pd.Series(["a"] * 800 + ["b"] * 200)
    shifted = pd.Series(["a"] * 200 + ["b"] * 800)
    assert chi2_pvalue(ref, shifted) < 0.001
    assert chi2_pvalue(ref, ref.copy()) > 0.5


def test_cvm_flags_shifted_numeric_column():
    rng = np.random.default_rng(0)
    ref = pd.DataFrame({"x": rng.normal(0, 1, 1000)})
    cur = pd.DataFrame({"x": rng.normal(1, 1, 1000)})
    assert drift_report(ref, cur).loc[0, "cvm_pvalue"] < 0.001


def test_holm_adjusted_is_never_below_raw():
    rng = np.random.default_rng(0)
    ref = pd.DataFrame({f"x{i}": rng.normal(size=300) for i in range(5)})
    cur = pd.DataFrame({f"x{i}": rng.normal(size=300) for i in range(5)})
    r = drift_report(ref, cur)
    assert (r["ks_p_adj"].astype(float) >= r["ks_pvalue"]).all()


def test_classifier_drift_separates_shifted_from_identical_distribution():
    from drift_report import classifier_drift

    rng = np.random.default_rng(0)
    ref = pd.DataFrame({"x": rng.normal(0, 1, 1000), "y": rng.normal(0, 1, 1000)})
    same = pd.DataFrame({"x": rng.normal(0, 1, 1000), "y": rng.normal(0, 1, 1000)})
    moved = pd.DataFrame({"x": rng.normal(2, 1, 1000), "y": rng.normal(0, 1, 1000)})
    assert classifier_drift(ref, moved)[0] > 0.8
    assert classifier_drift(ref, same)[0] < 0.6
    assert classifier_drift(ref, moved)[2].index[0] == "x"
