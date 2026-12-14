from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from eval_report import (
    build_report,
    calibration_by_slice,
    calibration_metrics,
    calibration_report,
    classification_metrics,
    detect_task,
    regression_metrics,
    reliability_plot,
    slice_breakdown,
)


def test_detect_task_classification():
    df = pd.DataFrame({"y_true": [0, 1, 0, 1], "y_pred": [0, 1, 1, 1]})
    assert detect_task(df) == "classification"


def test_detect_task_regression():
    df = pd.DataFrame({"y_true": [1.5, 2.7, 3.9], "y_pred": [1.4, 2.6, 4.0]})
    assert detect_task(df) == "regression"


def test_classification_metrics_perfect_predictions():
    df = pd.DataFrame({"y_true": [0, 1, 0, 1], "y_pred": [0, 1, 0, 1]})
    metrics = classification_metrics(df)
    assert metrics["accuracy"] == 1.0
    assert metrics["f1"] == 1.0


def test_regression_metrics_perfect_predictions():
    df = pd.DataFrame({"y_true": [1.0, 2.0, 3.0], "y_pred": [1.0, 2.0, 3.0]})
    metrics = regression_metrics(df)
    assert metrics["rmse"] == 0.0
    assert metrics["r2"] == 1.0


def test_calibration_report_no_yprob_column():
    df = pd.DataFrame({"y_true": [0, 1], "y_pred": [0, 1]})
    result = calibration_report(df)
    assert "No y_prob column" in result[0]


def test_slice_breakdown():
    df = pd.DataFrame(
        {
            "y_true": [0, 1, 0, 1],
            "y_pred": [0, 1, 0, 0],
            "region": ["east", "east", "west", "west"],
        }
    )
    lines = slice_breakdown(df, "region", "classification")
    assert any("region=east" in line for line in lines)
    assert any("region=west" in line for line in lines)


def _calibrated(n: int = 20_000) -> pd.DataFrame:
    rng = np.random.default_rng(0)
    p = rng.uniform(0, 1, n)
    return pd.DataFrame({"y_true": rng.binomial(1, p), "y_prob": p})


def test_calibrated_probabilities_have_low_ece_and_positive_skill():
    m = calibration_metrics(_calibrated())
    assert m["ece_10bins"] < 0.02
    assert m["brier_skill"] > 0


def test_overconfident_probabilities_have_larger_ece():
    df = _calibrated()
    pushed = df.assign(y_prob=np.where(df["y_prob"] > 0.5, df["y_prob"] ** 0.2, df["y_prob"] ** 5))
    assert calibration_metrics(pushed)["ece_10bins"] > 5 * calibration_metrics(df)["ece_10bins"]


def test_brier_matches_hand_calculation_and_base_rate_has_zero_skill():
    df = pd.DataFrame({"y_true": [0, 1, 0, 1], "y_prob": [0.1, 0.8, 0.4, 0.5]})
    expected = np.mean([0.1**2, 0.2**2, 0.4**2, 0.5**2])
    assert calibration_metrics(df)["brier"] == pytest.approx(expected)
    const = df.assign(y_prob=0.5)
    assert calibration_metrics(const)["brier_skill"] == pytest.approx(0.0)


def test_calibration_rejects_multiclass_target():
    df = pd.DataFrame({"y_true": [0, 1, 2, 1], "y_prob": [0.1, 0.8, 0.4, 0.5]})
    with pytest.raises(ValueError, match="binary"):
        calibration_metrics(df)


def test_calibration_rejects_out_of_range_probabilities():
    df = pd.DataFrame({"y_true": [0, 1, 0, 1], "y_prob": [0.1, 1.3, 0.4, 0.5]})
    with pytest.raises(ValueError, match="\\[0, 1\\]"):
        calibration_metrics(df)


def test_calibration_by_slice_reports_n_per_slice():
    df = _calibrated(2000).assign(region=lambda d: np.where(d.index % 2, "east", "west"))
    lines = calibration_by_slice(df, "region")
    assert any("region=east (n=1000)" in line for line in lines)
    assert any("region=west (n=1000)" in line for line in lines)


def test_reliability_plot_writes_png(tmp_path):
    path = reliability_plot(_calibrated(2000), tmp_path)
    assert Path(path).exists() and path.endswith("reliability.png")


def test_detect_task_float_encoded_labels_are_classification():
    df = pd.DataFrame({"y_true": [0.0, 1.0, 1.0, 0.0], "y_pred": [0.0, 1.0, 0.0, 0.0]})
    assert detect_task(df) == "classification"


def test_slice_breakdown_shows_recall_so_an_imbalanced_slice_is_not_hidden():
    df = pd.DataFrame(
        {
            "y_true": [0] * 19 + [1] + [0, 1, 0, 1],
            "y_pred": [0] * 20 + [0, 1, 0, 1],
            "g": ["a"] * 20 + ["b"] * 4,
        }
    )
    line = next(x for x in slice_breakdown(df, "g", "classification") if "g=a" in x)
    assert "accuracy=0.9500" in line
    assert "recall=0.0000" in line


def test_slice_breakdown_uses_the_averaging_of_the_full_data():
    df = pd.DataFrame(
        {"y_true": [0, 1, 0, 1, 1], "y_pred": [0, 1, 0, 0, 1], "g": ["a", "a", "a", "b", "b"]}
    )
    # slice b holds only class 1: its recall must still be the binary one (1 of 2)
    line = next(x for x in slice_breakdown(df, "g", "classification") if "g=b" in x)
    assert "recall=0.5000" in line


def test_slice_breakdown_keeps_rows_with_a_missing_slice_value():
    df = pd.DataFrame({"y_true": [0, 1, 0, 1], "y_pred": [0, 1, 1, 1], "g": ["a", "a", None, None]})
    lines = slice_breakdown(df, "g", "classification")
    assert sum(int(x.split("n=")[1].split(")")[0]) for x in lines) == len(df)


def _report(tmp_path, df, **kw):
    path = tmp_path / "preds.csv"
    df.to_csv(path, index=False)
    return build_report(str(path), kw.pop("slice_col", None), tmp_path / "out", **kw)


def test_string_labels_are_classification():
    df = pd.DataFrame({"y_true": ["a", "b", "a"], "y_pred": ["a", "a", "a"]})
    assert detect_task(df) == "classification"


def test_task_flag_overrides_inference_and_drops_the_inferred_note(tmp_path):
    df = pd.DataFrame({"y_true": [1, 2, 3, 4] * 5, "y_pred": [1, 2, 3, 5] * 5})
    assert "inferred as classification" in _report(tmp_path, df)
    out = _report(tmp_path, df, task="regression")
    assert "(regression)" in out and "inferred" not in out


def test_multiclass_with_y_prob_reports_instead_of_raising(tmp_path):
    rng = np.random.default_rng(0)
    df = pd.DataFrame(
        {
            "y_true": rng.integers(0, 3, 60),
            "y_pred": rng.integers(0, 3, 60),
            "y_prob": rng.random(60),
        }
    )
    out = _report(tmp_path, df)
    assert "### Metrics" in out and "calibration was skipped" in out


def test_report_flags_small_slices_and_constant_probabilities(tmp_path):
    rng = np.random.default_rng(0)
    df = pd.DataFrame(
        {
            "y_true": rng.integers(0, 2, 60),
            "y_pred": rng.integers(0, 2, 60),
            "y_prob": 0.5,
            "g": ["a"] * 58 + ["b"] * 2,
        }
    )
    out = _report(tmp_path, df, slice_col="g")
    assert "b (n=2)" in out and "only 1 distinct values" in out
