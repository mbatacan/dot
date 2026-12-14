#!/usr/bin/env python3
"""Compare MLflow runs: rank by a metric, show which params differ across the top
runs, and flag runs that look suspicious (too-good metric, train/val gap, missing
seed, non-FINISHED status).

Input is either a CSV export of `mlflow.search_runs()` or an MLflow experiment
name (needs the `mlflow` dependency group and a reachable tracking URI).
"""

import argparse
from pathlib import Path

import pandas as pd

SUSPICIOUS_ABOVE = 0.99
MAX_TRAIN_VAL_GAP = 0.05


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


def rank_runs(runs: pd.DataFrame, metric: str, mode: str, top: int) -> pd.DataFrame:
    """Return the top-N runs by `metrics.<metric>`; mode is 'max' or 'min'."""
    col = f"metrics.{metric}"
    if col not in runs.columns:
        raise KeyError(
            f"{col} not found. Available: {[c for c in runs if c.startswith('metrics.')]}"
        )
    return runs.sort_values(col, ascending=(mode == "min")).head(top)


def diff_params(runs: pd.DataFrame) -> pd.DataFrame:
    """Return only the `params.*` columns whose value differs across the given runs."""
    params = runs[[c for c in runs.columns if c.startswith("params.")]]
    varying = [c for c in params.columns if params[c].nunique(dropna=False) > 1]
    return params[varying].set_index(runs["run_id"])


def flag_suspicious(
    runs: pd.DataFrame,
    metric: str,
    train_metric: str | None = None,
    suspicious_above: float = SUSPICIOUS_ABOVE,
    max_gap: float = MAX_TRAIN_VAL_GAP,
) -> dict[str, list[str]]:
    """Map run_id -> reasons it deserves a second look; clean runs are omitted."""
    flags: dict[str, list[str]] = {}
    for _, run in runs.iterrows():
        reasons = []
        if run.get("status", "FINISHED") != "FINISHED":
            reasons.append(f"status {run['status']}")
        if run[f"metrics.{metric}"] > suspicious_above:
            reasons.append(f"{metric} above {suspicious_above} looks too good (leakage?)")
        if train_metric and run[f"metrics.{train_metric}"] - run[f"metrics.{metric}"] > max_gap:
            gap = run[f"metrics.{train_metric}"] - run[f"metrics.{metric}"]
            reasons.append(f"train/val gap {gap:.3f} (overfit?)")
        if "params.seed" in runs.columns and pd.isna(run["params.seed"]):
            reasons.append("no seed param logged (not reproducible)")
        if reasons:
            flags[run["run_id"]] = reasons
    return flags


def load_runs(source: str) -> pd.DataFrame:
    """Load runs from a CSV/Parquet export, or from MLflow if `source` isn't a file."""
    if Path(source).suffix:
        return load_table(source)
    import mlflow  # optional `mlflow` dependency group

    return mlflow.search_runs(experiment_names=[source])


def main() -> None:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="runs CSV/Parquet export, or an MLflow experiment name")
    parser.add_argument("--metric", required=True, help="metric name without the 'metrics.' prefix")
    parser.add_argument("--mode", choices=["max", "min"], default="max")
    parser.add_argument("--top", type=int, default=5)
    parser.add_argument("--train-metric", help="train-side metric, enables the train/val gap check")
    args = parser.parse_args()

    runs = load_runs(args.source)
    ranked = rank_runs(runs, args.metric, args.mode, args.top)
    print(f"Top {len(ranked)} of {len(runs)} runs by {args.metric} ({args.mode}):")
    print(ranked[["run_id", f"metrics.{args.metric}"]].to_string(index=False))

    print("\nParams that differ across these runs:")
    print(diff_params(ranked).to_string())

    flags = flag_suspicious(ranked, args.metric, args.train_metric)
    print("\nSuspicious runs:" if flags else "\nNo suspicious runs among the top runs.")
    for run_id, reasons in flags.items():
        print(f"  {run_id}: " + "; ".join(reasons))


if __name__ == "__main__":
    main()
