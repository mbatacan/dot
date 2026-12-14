#!/usr/bin/env python3
"""Run standard data quality checks on a tabular file: row count deviation,
key uniqueness, null ratios, dtype stability, and schema diff against a
saved snapshot.
"""

import argparse
import json
from pathlib import Path

import pandas as pd

ROW_COUNT_TOLERANCE_PCT = 10.0
NULL_WARN_THRESHOLD = 0.01
NULL_FAIL_THRESHOLD = 0.05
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


def check_row_count(n: int, expected_rows: int | None) -> str:
    """Format the row-count check line."""
    if not expected_rows:
        return f"Row count: {n} (no expected_rows given, SKIP)"
    pct_diff = abs(n - expected_rows) / expected_rows * 100
    status = "PASS" if pct_diff <= ROW_COUNT_TOLERANCE_PCT else "FAIL"
    return f"Row count: {n} | expected {expected_rows} | Δ{pct_diff:.1f}% | {status}"


def check_key_uniqueness(df, key: str | None) -> str:
    """Format the primary-key uniqueness check line."""
    if not key:
        return "Key uniqueness: SKIP (no key given)"
    if key not in df.columns:
        return f"Key uniqueness: FAIL — column '{key}' not found"
    dup_count = df.duplicated(subset=[key]).sum()
    status = "PASS" if dup_count == 0 else "FAIL"
    return f"Key '{key}' duplicates: {dup_count} | {status}"


def check_nulls(df) -> list[str]:
    """Format the null-ratio check lines, one per column with nulls."""
    null_pct = df.isnull().mean()
    lines = []
    for col, pct in null_pct.sort_values(ascending=False).items():
        if pct <= 0:
            continue
        flag = "FAIL" if pct > NULL_FAIL_THRESHOLD else "WARN"
        lines.append(f"  {col}: {pct:.1%} [{flag}]")
    if not lines:
        lines.append("  All columns clean [PASS]")
    return lines


def check_dtype_stability(df) -> list[str]:
    """Flag object columns whose values mostly parse as numeric."""
    import pandas as pd

    flags = []
    for col in df.select_dtypes(include=["object", "string"]):
        coerced = pd.to_numeric(df[col], errors="coerce")
        if coerced.notna().mean() > NUMERIC_LOOKING_THRESHOLD:
            flags.append(f"  WARN: '{col}' stored as object but looks numeric")
    return flags or ["  No dtype issues detected"]


def check_schema_diff(df, snapshot_path: Path) -> list[str]:
    """Compare current dtypes against a saved JSON snapshot, if one exists."""
    if not snapshot_path.exists():
        return [f"No snapshot at {snapshot_path} — run with --save-schema to create one"]

    snapshot = json.loads(snapshot_path.read_text())
    current = {col: str(dtype) for col, dtype in df.dtypes.items()}

    added = sorted(set(current) - set(snapshot))
    dropped = sorted(set(snapshot) - set(current))
    changed = sorted(col for col in set(current) & set(snapshot) if current[col] != snapshot[col])

    lines = []
    if added:
        lines.append(f"  Added columns: {added}")
    if dropped:
        lines.append(f"  Dropped columns: {dropped}")
    if changed:
        lines.append(f"  Dtype changed: {[(c, snapshot[c], current[c]) for c in changed]}")
    if not (added or dropped or changed):
        lines.append("  No schema drift")
    return lines


def main() -> None:
    """Parse CLI args, run all checks, and print the report."""
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    parser.add_argument("--key", default=None)
    parser.add_argument("--expected-rows", type=int, default=None)
    parser.add_argument(
        "--save-schema", action="store_true", help="Write a schema snapshot instead of diffing."
    )
    args = parser.parse_args()

    df = load_table(args.path)
    snapshot_path = Path("schemas") / f"{Path(args.path).name}.json"

    if args.save_schema:
        snapshot_path.parent.mkdir(exist_ok=True)
        schema = {col: str(dtype) for col, dtype in df.dtypes.items()}
        snapshot_path.write_text(json.dumps(schema, indent=2))
        print(f"Schema snapshot saved to {snapshot_path}")
        return

    print(f"## Data Quality Report: {args.path}\n")
    print(check_row_count(len(df), args.expected_rows))
    print(check_key_uniqueness(df, args.key))
    print("\nNull ratios:")
    print("\n".join(check_nulls(df)))
    print("\nDtype stability:")
    print("\n".join(check_dtype_stability(df)))
    print("\nSchema diff:")
    print("\n".join(check_schema_diff(df, snapshot_path)))


if __name__ == "__main__":
    main()
