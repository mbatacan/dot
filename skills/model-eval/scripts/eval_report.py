#!/usr/bin/env python3
"""Evaluate model predictions from an exported CSV of y_true/y_pred (and
optionally y_prob, and a slice column): task-appropriate metrics, baseline
comparison, calibration (metrics, deciles, reliability plot), per-slice
breakdown, and worst-error rows.

Works from exported predictions rather than a live model object, so it's
independent of framework (sklearn, XGBoost, PyTorch, ...) and doesn't need
to re-run inference.
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

N_WORST_ERRORS = 10
N_CALIBRATION_BUCKETS = 10
ECE_BINS = 10
MIN_SLICE_N = 30


def load_table(path: str) -> pd.DataFrame:
    """Load a CSV, Parquet, JSON, or Feather file, chosen by extension."""
    readers = {
        ".csv": pd.read_csv,
        ".parquet": pd.read_parquet,
        ".json": pd.read_json,
        ".feather": pd.read_feather,
    }
    suffix = Path(path).suffix.lower()
    if suffix not in readers:
        raise ValueError(
            f"Unsupported file type '{suffix}' for {path}. Supported: {sorted(readers)}"
        )
    return readers[suffix](path)


def detect_task(df) -> str:
    """Guess classification vs. regression from y_true's distinct value count."""
    y_true = df["y_true"].dropna()
    if not pd.api.types.is_numeric_dtype(y_true):
        return "classification"
    integer_valued = bool((y_true % 1 == 0).all())
    return "classification" if y_true.nunique() <= 20 and integer_valued else "regression"


def classification_metrics(df, average: str | None = None) -> dict[str, float]:
    """Compute accuracy, precision, recall, F1; `average` defaults from this frame's classes."""
    from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

    y_true, y_pred = df["y_true"], df["y_pred"]
    average = average or ("binary" if y_true.nunique() == 2 else "macro")
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, average=average, zero_division=0),
        "recall": recall_score(y_true, y_pred, average=average, zero_division=0),
        "f1": f1_score(y_true, y_pred, average=average, zero_division=0),
    }


def regression_metrics(df) -> dict[str, float]:
    """Compute RMSE, MAE, R² for a regression task."""
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

    y_true, y_pred = df["y_true"], df["y_pred"]
    return {
        "rmse": mean_squared_error(y_true, y_pred) ** 0.5,
        "mae": mean_absolute_error(y_true, y_pred),
        "r2": r2_score(y_true, y_pred),
    }


def calibration_report(df) -> list[str]:
    """Bucket y_prob into deciles and compare mean predicted vs. mean actual."""
    if "y_prob" not in df.columns:
        return ["No y_prob column — skipping calibration"]
    bucketed = df.copy()
    bucketed["bucket"] = pd.qcut(bucketed["y_prob"], N_CALIBRATION_BUCKETS, duplicates="drop")
    grouped = bucketed.groupby("bucket", observed=True).agg(
        mean_pred=("y_prob", "mean"), mean_actual=("y_true", "mean"), n=("y_true", "size")
    )
    return [
        f"  {idx}: predicted={row.mean_pred:.3f} actual={row.mean_actual:.3f} (n={row.n})"
        for idx, row in grouped.iterrows()
    ]


def check_probabilities(df) -> None:
    """Raise if y_prob is not a probability for a binary 0/1 y_true."""
    if not set(df["y_true"].unique()) <= {0, 1}:
        raise ValueError(
            "y_prob calibration needs a binary y_true in {0, 1}; "
            f"got values {sorted(df['y_true'].unique())[:5]}"
        )
    if df["y_prob"].isna().any() or not df["y_prob"].between(0, 1).all():
        raise ValueError("y_prob must be probabilities in [0, 1] with no NaN")


def expected_calibration_error(y_true, y_prob, bins: int = ECE_BINS) -> float:
    """Weighted mean |mean predicted - observed rate| over equal-width probability bins."""
    y_true = np.asarray(y_true, dtype=float)
    y_prob = np.asarray(y_prob, dtype=float)
    idx = np.minimum((y_prob * bins).astype(int), bins - 1)
    ece = 0.0
    for b in range(bins):
        mask = idx == b
        if mask.any():
            ece += mask.mean() * abs(y_prob[mask].mean() - y_true[mask].mean())
    return float(ece)


def calibration_metrics(df) -> dict[str, float]:
    """Brier score, Brier skill vs. the base rate, log loss, and ECE for a binary task."""
    from sklearn.metrics import brier_score_loss, log_loss

    check_probabilities(df)
    y_true, y_prob = df["y_true"], df["y_prob"]
    brier = brier_score_loss(y_true, y_prob)
    brier_baseline = brier_score_loss(y_true, np.full(len(y_true), y_true.mean()))
    return {
        "brier": brier,
        "brier_baseline": brier_baseline,
        "brier_skill": 1 - brier / brier_baseline if brier_baseline > 0 else float("nan"),
        "log_loss": log_loss(y_true, y_prob.clip(1e-15, 1 - 1e-15), labels=[0, 1]),
        f"ece_{ECE_BINS}bins": expected_calibration_error(y_true, y_prob),
    }


def calibration_by_slice(df, slice_col: str) -> list[str]:
    """ECE and Brier per value of the slice column."""
    from sklearn.metrics import brier_score_loss

    lines = []
    for value, group in df.groupby(slice_col, dropna=False):
        ece = expected_calibration_error(group["y_true"], group["y_prob"])
        brier = brier_score_loss(group["y_true"], group["y_prob"])
        lines.append(f"  {slice_col}={value} (n={len(group)}): ece={ece:.4f} brier={brier:.4f}")
    return lines


def reliability_plot(df, out_dir: Path) -> str:
    """Save a reliability curve (quantile bins) over a histogram of y_prob; return the path."""
    from sklearn.calibration import calibration_curve

    frac_pos, mean_pred = calibration_curve(
        df["y_true"], df["y_prob"], n_bins=N_CALIBRATION_BUCKETS, strategy="quantile"
    )
    fig, (ax_r, ax_h) = plt.subplots(
        2, 1, figsize=(5, 6), gridspec_kw={"height_ratios": [3, 1]}, sharex=True
    )
    ax_r.plot([0, 1], [0, 1], "k--", label="perfectly calibrated")
    ax_r.plot(mean_pred, frac_pos, "o-", label="model")
    ax_r.set_ylabel("observed rate")
    ax_r.legend(loc="upper left")
    ax_h.hist(df["y_prob"], bins=20, range=(0, 1))
    ax_h.set_xlabel("predicted probability")
    ax_h.set_ylabel("count")
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "reliability.png"
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)
    return str(path)


def slice_breakdown(df, slice_col: str, task: str) -> list[str]:
    """Compute every metric per value of the slice column, with the full data's averaging."""
    if task == "classification":
        average = "binary" if df["y_true"].nunique() == 2 else "macro"

        def metric_fn(group):
            return classification_metrics(group, average)

    else:
        metric_fn = regression_metrics
    lines = []
    for value, group in df.groupby(slice_col, dropna=False):
        metrics = ", ".join(f"{k}={v:.4f}" for k, v in metric_fn(group).items())
        lines.append(f"  {slice_col}={value} (n={len(group)}): {metrics}")
    return lines


def worst_errors(df, task: str) -> str:
    """Return the N rows with the largest prediction error, as a string."""
    scored = df.copy()
    if task == "regression":
        scored["error"] = (scored["y_true"] - scored["y_pred"]).abs()
    else:
        scored["error"] = (scored["y_true"] != scored["y_pred"]).astype(int)
    return scored.sort_values("error", ascending=False).head(N_WORST_ERRORS).to_string()


def report_caveats(df, task: str, inferred: bool, slice_col: str | None) -> list[str]:
    """List what the numbers above rest on, so a reader can check it instead of trusting it."""
    notes = []
    if inferred:
        notes.append(
            f"Task was inferred as {task} from {df['y_true'].nunique()} distinct y_true values; "
            "pass --task to override."
        )
    if task == "classification" and df["y_true"].nunique() == 2:
        notes.append("Binary metrics treat label 1 as the positive class.")
    if "y_prob" in df.columns:
        if task != "classification" or not set(df["y_true"].unique()) <= {0, 1}:
            notes.append(
                "y_prob present but calibration was skipped: it needs a binary 0/1 y_true."
            )
        else:
            if df["y_prob"].nunique() < ECE_BINS:
                notes.append(
                    f"y_prob has only {df['y_prob'].nunique()} distinct values; "
                    "decile buckets and the reliability curve are coarse."
                )
            notes.append("brier_baseline uses this eval set's base rate, not the training rate.")
    if slice_col:
        sizes = df.groupby(slice_col, dropna=False).size()
        small = [f"{k} (n={v})" for k, v in sizes.items() if v < MIN_SLICE_N]
        if small:
            notes.append(f"Slices under n={MIN_SLICE_N}, treat as noise: {', '.join(small)}.")
    return notes


def build_report(path: str, slice_col: str | None, out_dir: Path, task: str | None = None) -> str:
    """Build the full evaluation report as markdown."""
    df = load_table(path)
    inferred = task is None
    task = task or detect_task(df)

    lines = [f"## Model Evaluation: {Path(path).name} ({task})", ""]

    metrics = classification_metrics(df) if task == "classification" else regression_metrics(df)
    lines.append("### Metrics")
    lines.extend(f"- {k}: {v:.4f}" for k, v in metrics.items())

    calibratable = task == "classification" and set(df["y_true"].unique()) <= {0, 1}
    if calibratable and "y_prob" in df.columns:
        lines.append("\n### Calibration")
        lines.extend(f"- {k}: {v:.4f}" for k, v in calibration_metrics(df).items())
        lines.append("\nDecile buckets (mean predicted vs. observed):")
        lines.extend(calibration_report(df))
        lines.append(f"\nReliability plot: {reliability_plot(df, out_dir)}")
        if slice_col:
            lines.append(f"\nCalibration per slice ({slice_col}):")
            lines.extend(calibration_by_slice(df, slice_col))

    if slice_col:
        lines.append(f"\n### Per-slice breakdown ({slice_col})")
        lines.extend(slice_breakdown(df, slice_col, task))

    lines.append(f"\n### Worst {N_WORST_ERRORS} errors")
    lines.append(worst_errors(df, task))

    caveats = report_caveats(df, task, inferred, slice_col)
    if caveats:
        lines.append("\n### Caveats")
        lines.extend(f"- {c}" for c in caveats)

    return "\n".join(lines)


def main() -> None:
    """Parse CLI args and print the evaluation report."""
    parser = argparse.ArgumentParser()
    parser.add_argument("path", help="CSV/Parquet with y_true, y_pred, [y_prob], [slice column]")
    parser.add_argument("--slice-col", default=None)
    parser.add_argument("--task", choices=["classification", "regression"], default=None)
    parser.add_argument("--out", default="reports/model_eval", help="Directory for the plots")
    args = parser.parse_args()
    print(build_report(args.path, args.slice_col, Path(args.out), args.task))


if __name__ == "__main__":
    main()
