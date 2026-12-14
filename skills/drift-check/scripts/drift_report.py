#!/usr/bin/env python3
"""Compare a reference table against a current table and report per-column drift:
PSI (numeric via reference quantile bins, categorical via category share), KS and
Cramer-von Mises tests for numeric columns, a chi-square test for categorical ones
(all Holm-adjusted across columns), null-rate delta, and categories unseen in the
reference. `--classifier` adds a multivariate test: can a model tell the tables apart?

Works on any two tables, including prediction columns, so it covers both input
drift and prediction drift.
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

PSI_MODERATE = 0.1
PSI_HIGH = 0.25
EPS = 1e-4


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


def severity(psi: float) -> str:
    """Map a PSI value to ok / moderate / high using the standard 0.1 / 0.25 cutoffs."""
    if psi < PSI_MODERATE:
        return "ok"
    return "moderate" if psi < PSI_HIGH else "high"


def _psi(ref_share: np.ndarray, cur_share: np.ndarray) -> float:
    """PSI from two aligned share vectors, with a floor so empty bins don't blow up."""
    ref_share = np.clip(ref_share, EPS, None)
    cur_share = np.clip(cur_share, EPS, None)
    return float(np.sum((cur_share - ref_share) * np.log(cur_share / ref_share)))


def numeric_psi(ref: pd.Series, cur: pd.Series, bins: int = 10) -> float:
    """PSI of a numeric column using quantile bins computed on the reference."""
    ref, cur = ref.dropna(), cur.dropna()
    edges = np.unique(np.quantile(ref, np.linspace(0, 1, bins + 1)))
    if len(edges) < 2:
        raise ValueError("Reference column is constant; PSI is undefined")
    edges[0], edges[-1] = -np.inf, np.inf
    ref_share = np.histogram(ref, edges)[0] / len(ref)
    cur_share = np.histogram(cur, edges)[0] / len(cur)
    return _psi(ref_share, cur_share)


def categorical_psi(ref: pd.Series, cur: pd.Series) -> float:
    """PSI of a categorical column over the union of observed categories."""
    ref_share = ref.dropna().value_counts(normalize=True)
    cur_share = cur.dropna().value_counts(normalize=True)
    cats = ref_share.index.union(cur_share.index)
    return _psi(
        ref_share.reindex(cats, fill_value=0).to_numpy(),
        cur_share.reindex(cats, fill_value=0).to_numpy(),
    )


def holm(pvalues: list[float]) -> list[float]:
    """Holm-Bonferroni adjusted p-values, returned in the input order."""
    m = len(pvalues)
    order = np.argsort(pvalues)
    adjusted = np.empty(m)
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, (m - rank) * pvalues[idx])
        adjusted[idx] = min(1.0, running)
    return adjusted.tolist()


def chi2_pvalue(ref: pd.Series, cur: pd.Series) -> float:
    """Chi-square test of independence between table (reference vs current) and category."""
    from scipy.stats import chi2_contingency

    counts = pd.concat(
        [ref.dropna().value_counts(), cur.dropna().value_counts()], axis=1, keys=["ref", "cur"]
    ).fillna(0)
    if len(counts) < 2:
        raise ValueError("Only one category across both tables; chi-square is undefined")
    return float(chi2_contingency(counts.to_numpy())[1])


def classifier_drift(
    ref: pd.DataFrame, cur: pd.DataFrame, max_rows: int = 50_000, seed: int = 0
) -> tuple[float, float, pd.Series]:
    """Cross-validated AUC of a model telling reference from current rows (0.5 = no drift).

    Returns the mean AUC, its fold standard deviation, and permutation importances by column.
    Rows are subsampled to max_rows per table so the cost stays bounded.
    """
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.inspection import permutation_importance
    from sklearn.model_selection import cross_val_score

    cols = [c for c in ref.columns if c in cur.columns]
    ref, cur = ref[cols], cur[cols]
    if len(ref) > max_rows:
        ref = ref.sample(max_rows, random_state=seed)
    if len(cur) > max_rows:
        cur = cur.sample(max_rows, random_state=seed)
    X = pd.concat([ref, cur], ignore_index=True)
    for c in X.columns[~X.apply(pd.api.types.is_numeric_dtype)]:
        X[c] = X[c].astype("category")
    y = np.r_[np.zeros(len(ref)), np.ones(len(cur))]
    model = HistGradientBoostingClassifier(categorical_features="from_dtype", random_state=seed)
    scores = cross_val_score(model, X, y, cv=5, scoring="roc_auc")
    model.fit(X, y)
    imp = permutation_importance(
        model, X, y, scoring="roc_auc", n_repeats=3, random_state=seed
    ).importances_mean
    return float(scores.mean()), float(scores.std()), pd.Series(imp, index=cols).nlargest(5)


def drift_report(ref: pd.DataFrame, cur: pd.DataFrame, bins: int = 10) -> pd.DataFrame:
    """One row per shared column: psi, severity, p-values (raw and Holm), null_delta, unseen."""
    from scipy.stats import cramervonmises_2samp, ks_2samp

    rows = []
    for col in [c for c in ref.columns if c in cur.columns]:
        is_numeric = pd.api.types.is_numeric_dtype(ref[col])
        row = {
            "column": col,
            "null_delta": cur[col].isnull().mean() - ref[col].isnull().mean(),
            "ks_pvalue": None,
            "cvm_pvalue": None,
            "chi2_pvalue": None,
            "unseen_categories": [],
        }
        if is_numeric:
            row["psi"] = numeric_psi(ref[col], cur[col], bins)
            a, b = ref[col].dropna(), cur[col].dropna()
            row["ks_pvalue"] = float(ks_2samp(a, b).pvalue)
            row["cvm_pvalue"] = float(cramervonmises_2samp(a, b).pvalue)
        else:
            row["psi"] = categorical_psi(ref[col], cur[col])
            row["chi2_pvalue"] = chi2_pvalue(ref[col], cur[col])
            seen = set(ref[col].dropna().unique())
            row["unseen_categories"] = sorted(set(cur[col].dropna().unique()) - seen)
        row["severity"] = severity(row["psi"])
        rows.append(row)
    report = pd.DataFrame(rows)
    for name in ("ks", "cvm", "chi2"):
        has = report[f"{name}_pvalue"].notna()
        report[f"{name}_p_adj"] = None
        if has.any():
            report.loc[has, f"{name}_p_adj"] = holm(report.loc[has, f"{name}_pvalue"].tolist())
    return report


def main() -> None:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference")
    parser.add_argument("current")
    parser.add_argument("--cols", nargs="*", help="Restrict to these columns")
    parser.add_argument("--psi-bins", type=int, default=10)
    parser.add_argument(
        "--classifier", action="store_true", help="Add a multivariate classifier two-sample test"
    )
    parser.add_argument(
        "--max-rows", type=int, default=50_000, help="Per-table cap for --classifier"
    )
    args = parser.parse_args()

    ref, cur = load_table(args.reference), load_table(args.current)
    if args.cols:
        ref, cur = ref[args.cols], cur[args.cols]

    shared = [c for c in ref.columns if c in cur.columns]
    print(f"Reference rows: {len(ref)} | Current rows: {len(cur)} | Shared columns: {len(shared)}")
    only_ref = sorted(set(ref.columns) - set(cur.columns))
    only_cur = sorted(set(cur.columns) - set(ref.columns))
    if only_ref:
        print(f"Columns only in reference: {only_ref}")
    if only_cur:
        print(f"Columns only in current: {only_cur}")

    report = drift_report(ref, cur, args.psi_bins).sort_values("psi", ascending=False)
    with pd.option_context("display.width", 200, "display.max_columns", None):
        print(report.to_string(index=False, float_format=lambda v: f"{v:.4f}"))

    if args.classifier:
        auc, spread, importance = classifier_drift(ref, cur, args.max_rows)
        print(
            f"\nClassifier drift: AUC {auc:.3f} +/- {spread:.3f} "
            f"(<= {args.max_rows} rows per table; 0.5 = indistinguishable)"
        )
        print("Columns that separate the tables most:")
        print(importance.to_string(float_format=lambda v: f"{v:.4f}"))


if __name__ == "__main__":
    main()
