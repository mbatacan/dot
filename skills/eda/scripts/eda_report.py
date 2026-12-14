#!/usr/bin/env python3
"""Print a standard EDA report for a tabular file: schema, nulls, numeric
distributions, categorical cardinality, and (optionally) target analysis.
"""

import argparse
from pathlib import Path

import pandas as pd

SAMPLE_THRESHOLD = 500_000
SAMPLE_SIZE = 50_000
SKEW_THRESHOLD = 3.0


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


def build_report(path: str, target: str | None) -> str:
    """Build the full EDA report as a markdown string.

    Args:
        path: Path to the tabular file.
        target: Optional target column for correlation analysis.

    Returns:
        The rendered markdown report.
    """
    df = load_table(path)
    sampled = False
    if len(df) > SAMPLE_THRESHOLD:
        df = df.sample(SAMPLE_SIZE, random_state=42)
        sampled = True

    lines = [f"## EDA Report: {Path(path).name}", ""]
    lines.append(f"**Shape**: {df.shape[0]} rows × {df.shape[1]} columns  ")
    lines.append(f"**Sampled**: {'yes (50k of full file)' if sampled else 'no'}")
    lines.append("")

    lines.append("### Schema")
    lines.append(df.dtypes.astype(str).to_string())
    lines.append("")

    null_pct = df.isnull().mean().sort_values(ascending=False)
    lines.append("### Nulls")
    lines.append(null_pct[null_pct > 0].to_string() if null_pct.any() else "None")
    lines.append("")
    lines.append(f"### Duplicates\n{df.duplicated().sum()} duplicate rows")
    lines.append("")

    numeric = df.select_dtypes("number")
    lines.append("### Numeric Summary")
    lines.append(numeric.describe().to_string() if not numeric.empty else "No numeric columns")
    skewed = numeric.skew().abs()
    skewed = skewed[skewed > SKEW_THRESHOLD]
    if not skewed.empty:
        lines.append("")
        lines.append(f"Skewed (|skew|>{SKEW_THRESHOLD}): {skewed.round(2).to_dict()}")
    lines.append("")

    lines.append("### Categorical Summary")
    cat_cols = df.select_dtypes(include=["object", "string"])
    if cat_cols.empty:
        lines.append("No categorical columns")
    else:
        for col in cat_cols:
            n = df[col].nunique()
            top = df[col].value_counts().head(3).to_dict()
            lines.append(f"- {col}: {n} unique | top: {top}")
    lines.append("")

    flags = []
    for col in df.columns:
        if df[col].nunique(dropna=False) <= 1:
            flags.append(f"Constant column: {col}")
    high_null = null_pct[null_pct > 0.5]
    for col, pct in high_null.items():
        flags.append(f"High null: {col} at {pct:.0%}")

    if target and target in df.columns:
        lines.append(f"### Target: {target}")
        lines.append(df[target].value_counts(normalize=True).head(10).to_string())
        numeric_no_target = numeric.drop(columns=[target], errors="ignore")
        if not numeric_no_target.empty and target in numeric.columns:
            corr = numeric.corr()[target].drop(target, errors="ignore").abs()
            corr = corr.sort_values(ascending=False)
            lines.append("")
            lines.append("Top correlations with target:")
            lines.append(corr.head(10).to_string())
            leak = corr[corr >= 0.95]
            for col, r in leak.items():
                flags.append(f"Possible leakage: {col} (|r|={r:.2f})")
        lines.append("")
    elif target:
        lines.append(f"### Target: {target}")
        lines.append(f"Column '{target}' not found in data.")
        lines.append("")

    lines.append("### Flags")
    if flags:
        lines.extend(f"- {f}" for f in flags)
    else:
        lines.append("None")

    return "\n".join(lines)


def main() -> None:
    """Parse CLI args and print the EDA report."""
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    parser.add_argument("--target", default=None)
    args = parser.parse_args()

    print(build_report(args.path, args.target))


if __name__ == "__main__":
    main()
