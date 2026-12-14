#!/usr/bin/env python3
"""Profile a tabular file's cleaning needs: per-column null strategy
suggestion, duplicate rows, outlier candidates (IQR method), and dtype
coercion candidates. Produces a proposal, not a cleaning action.
"""

import argparse
from pathlib import Path

import pandas as pd

HIGH_NULL_DROP_THRESHOLD = 0.6
LOW_NULL_IMPUTE_THRESHOLD = 0.05
IQR_MULTIPLIER = 1.5
NUMERIC_LOOKING_THRESHOLD = 0.8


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


def suggest_null_strategy(col: str, null_pct: float, dtype: str) -> str:
    """Suggest a null-handling strategy for one column.

    Args:
        col: Column name (used only for readability in the message).
        null_pct: Fraction of rows that are null for this column.
        dtype: The column's pandas dtype as a string.

    Returns:
        A short suggestion string.
    """
    if null_pct == 0:
        return "no nulls"
    if null_pct > HIGH_NULL_DROP_THRESHOLD:
        return f"{null_pct:.0%} null — consider dropping the column"
    if null_pct <= LOW_NULL_IMPUTE_THRESHOLD:
        return f"{null_pct:.0%} null — drop rows or impute (low impact either way)"
    if "float" in dtype or "int" in dtype:
        return f"{null_pct:.0%} null — impute with median (or a flag column + 0)"
    return f"{null_pct:.0%} null — impute with mode or an explicit 'missing' category"


def find_outlier_candidates(df, numeric_cols: list[str]) -> dict[str, int]:
    """Count IQR-method outliers per numeric column.

    Args:
        df: The DataFrame to scan.
        numeric_cols: Names of numeric columns to check.

    Returns:
        Mapping of column name to outlier row count, for columns with any.
    """
    counts = {}
    for col in numeric_cols:
        q1, q3 = df[col].quantile(0.25), df[col].quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            continue
        lower, upper = q1 - IQR_MULTIPLIER * iqr, q3 + IQR_MULTIPLIER * iqr
        n_outliers = ((df[col] < lower) | (df[col] > upper)).sum()
        if n_outliers > 0:
            counts[col] = int(n_outliers)
    return counts


def find_numeric_looking_objects(df) -> list[str]:
    """Find object columns whose values mostly parse as numbers."""
    import pandas as pd

    flagged = []
    for col in df.select_dtypes(include=["object", "string"]):
        coerced = pd.to_numeric(df[col], errors="coerce")
        if coerced.notna().mean() > NUMERIC_LOOKING_THRESHOLD:
            flagged.append(col)
    return flagged


def build_report(path: str) -> str:
    """Build the cleaning proposal report as markdown."""
    df = load_table(path)
    null_pct = df.isnull().mean()

    lines = [f"## Cleaning Proposal: {Path(path).name}", ""]

    lines.append("### Null strategy per column")
    for col in df.columns:
        suggestion = suggest_null_strategy(col, null_pct[col], str(df[col].dtype))
        lines.append(f"- `{col}`: {suggestion}")

    dup_count = df.duplicated().sum()
    lines.append(
        f"\n### Duplicates\n{dup_count} fully duplicate rows"
        + (" — drop them" if dup_count else "")
    )

    numeric_cols = df.select_dtypes("number").columns.tolist()
    outliers = find_outlier_candidates(df, numeric_cols)
    lines.append("\n### Outlier candidates (IQR method, 1.5x)")
    if outliers:
        for col, n in outliers.items():
            lines.append(f"- `{col}`: {n} rows outside [Q1-1.5*IQR, Q3+1.5*IQR]")
    else:
        lines.append("None found")

    numeric_looking = find_numeric_looking_objects(df)
    lines.append("\n### Dtype coercion candidates")
    if numeric_looking:
        for col in numeric_looking:
            lines.append(
                f"- `{col}`: stored as object but looks numeric — consider `pd.to_numeric`"
            )
    else:
        lines.append("None found")

    return "\n".join(lines)


def main() -> None:
    """Parse CLI args and print the cleaning proposal."""
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    args = parser.parse_args()
    print(build_report(args.path))


if __name__ == "__main__":
    main()
