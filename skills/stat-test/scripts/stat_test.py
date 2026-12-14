#!/usr/bin/env python3
"""Significance testing for the DS workflow: nonparametric by default, parametric only when the
assumptions were checked and hold.

Modes: distribution, groups, anova, correlate, models. Every result reports an effect size and a
CI, multiple tests are Holm-corrected, and diagnostic plots are written as PNGs.
"""

import argparse
import re
from dataclasses import dataclass, field
from itertools import combinations
from pathlib import Path
from typing import Any

import checks
import numpy as np
import pandas as pd
import plots
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.anova import AnovaRM

MIN_GROUP_N = 3
SPARSE_EXPECTED = 5
PARAMETRIC_MODES = ("auto", "never")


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


@dataclass
class Report:
    """Printable result: titled tables, plain-language notes, and saved plot paths."""

    title: str
    sections: list[tuple[str, pd.DataFrame]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    plots: list[str] = field(default_factory=list)


def render(report: Report) -> str:
    """Format a Report as text for the terminal."""
    out = [f"# {report.title}"]
    for name, table in report.sections:
        out += ["", f"## {name}", table.to_string(index=False, float_format=lambda v: f"{v:.4g}")]
    if report.notes:
        out += ["", "## Notes", *[f"- {n}" for n in report.notes]]
    if report.plots:
        out += ["", "## Plots (read each one and interpret it)", *[f"- {p}" for p in report.plots]]
    return "\n".join(out)


def _require_columns(df: pd.DataFrame, cols: list[str]) -> None:
    """Raise if any named column is missing from df."""
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ValueError(f"Columns not found: {missing}. Available: {list(df.columns)}")


def _missing_note(df: pd.DataFrame, cols: list[str], what: str = "rows") -> list[str]:
    """Return a note saying how many rows a dropna on `cols` removes, and from which columns."""
    n_drop = len(df) - len(df[cols].dropna())
    if n_drop == 0:
        return []
    per_col = ", ".join(f"{c}={int(df[c].isna().sum())}" for c in cols if df[c].isna().any())
    return [
        f"Excluded {n_drop} of {len(df)} {what} with a missing value ({per_col}). "
        "Missingness may not be random: check how it relates to the group or target before "
        "trusting this result."
    ]


def _require_numeric(df: pd.DataFrame, col: str) -> None:
    """Raise if a column is not numeric."""
    if not pd.api.types.is_numeric_dtype(df[col]) or pd.api.types.is_bool_dtype(df[col]):
        raise ValueError(f"Column '{col}' must be numeric for this test (dtype {df[col].dtype})")


def _check_parametric(parametric: str) -> None:
    """Raise on an unknown parametric mode."""
    if parametric not in PARAMETRIC_MODES:
        raise ValueError(f"parametric must be one of {PARAMETRIC_MODES}, got {parametric!r}")


def _row(
    test: str,
    stat: float,
    p: float,
    effect_name: str,
    effect: float,
    ci: tuple[float, float] | None = None,
    ci_stat: str = "",
    **extra: Any,
) -> dict[str, Any]:
    """One result row with a uniform set of columns."""
    lo, hi = ci if ci else (np.nan, np.nan)
    return {
        **extra,
        "test": test,
        "statistic": stat,
        "p": p,
        "effect_size": effect_name,
        "effect": effect,
        "ci_of": ci_stat,
        "ci_lo": lo,
        "ci_hi": hi,
    }


def _with_holm(rows: list[dict[str, Any]], alpha: float) -> pd.DataFrame:
    """Build a table from rows and add Holm-adjusted p and a significance flag."""
    table = pd.DataFrame(rows)
    table["p_adj"] = checks.holm(table["p"].tolist())
    table["significant"] = table["p_adj"] < alpha
    return table


def _normality_table(samples: dict[str, np.ndarray], alpha: float) -> pd.DataFrame:
    """Per-sample normality results as a table."""
    rows = [{"sample": k, "n": len(v), **checks.normality(v, alpha)} for k, v in samples.items()]
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- distribution


def distribution(
    df: pd.DataFrame, cols: list[str], fit: list[str], alpha: float, out_dir: Path
) -> Report:
    """Describe each numeric column's shape, test normality, and optionally compare families."""
    _require_columns(df, cols)
    report = Report("Distribution check")
    rows, fit_rows = [], []
    for col in cols:
        _require_numeric(df, col)
        report.notes += _missing_note(df, [col])
        x = df[col].dropna().to_numpy(dtype=float)
        norm = checks.normality(x, alpha)
        ad_normal = bool(stats.anderson(x, dist="norm", method="interpolate").pvalue >= alpha)
        skew, kurt = abs(float(norm["skew"])), abs(float(norm["excess_kurtosis"]))
        if norm["normal"]:
            verdict = "ok"
        elif skew < 0.5 and kurt < 1:
            verdict = "mild departure (inspect Q-Q)"
        else:
            verdict = "non-normal"
        rows.append(
            {
                "column": col,
                "n": len(x),
                "median": float(np.median(x)),
                "mean": float(x.mean()),
                "normality_test": norm["test"],
                "p": norm["p"],
                "anderson_normal": ad_normal,
                "skew": norm["skew"],
                "excess_kurtosis": norm["excess_kurtosis"],
                "verdict": verdict,
            }
        )
        report.plots.append(plots.hist_qq(x, col, out_dir))
        for name in fit:
            dist = getattr(stats, name, None)
            if dist is None or not hasattr(dist, "fit"):
                raise ValueError(f"'{name}' is not a scipy.stats distribution with .fit")
            params = dist.fit(x)
            loglik = float(np.sum(dist.logpdf(x, *params)))
            aic = 2 * len(params) - 2 * loglik if np.isfinite(loglik) else np.nan
            ks_stat = float(stats.kstest(x, name, args=params).statistic)
            fit_rows.append({"column": col, "family": name, "aic": aic, "ks_distance": ks_stat})
    report.sections.append(("Shape and normality", pd.DataFrame(rows)))
    if fit_rows:
        fits = pd.DataFrame(fit_rows).sort_values(["column", "aic"])
        report.sections.append(("Fitted families (lower AIC is better)", fits))
        report.notes.append(
            "ks_distance is descriptive only: its p-value is invalid when parameters are "
            "estimated from the same data. Choose between families by AIC and the Q-Q plots."
        )
    report.notes.append(
        "Normality tests reject trivial departures at large n and have little power at small n. "
        "Trust the Q-Q plot and skew/kurtosis over the p-value alone."
    )
    return report


# --------------------------------------------------------------------------- groups


def _categorical_groups(df: pd.DataFrame, value: str, group: str, alpha: float) -> Report:
    """Chi-square (or Fisher for a sparse 2x2) test of a categorical value across groups."""
    table = pd.crosstab(df[group], df[value])
    if table.shape[0] < 2 or table.shape[1] < 2:
        raise ValueError(f"Need at least 2 levels in both '{group}' and '{value}'")
    chi2 = stats.chi2_contingency(table)
    sparse = chi2.expected_freq.min() < SPARSE_EXPECTED
    report = Report(f"{value} across {group} (categorical)")
    if table.shape == (2, 2) and sparse:
        res = stats.fisher_exact(table)
        row = _row(
            "fisher_exact",
            float(res.statistic),
            float(res.pvalue),
            "cramers_v",
            checks.cramers_v(table),
            n=int(table.to_numpy().sum()),
        )
    else:
        row = _row(
            "chi2",
            float(chi2.statistic),
            float(chi2.pvalue),
            "cramers_v",
            checks.cramers_v(table),
            n=int(table.to_numpy().sum()),
        )
        if sparse:
            report.notes.append(
                f"Expected counts below {SPARSE_EXPECTED} in some cells: chi-square is unreliable. "
                "Merge rare levels or use an exact/permutation test."
            )
    row["significant"] = row["p"] < alpha
    report.sections += [("Counts", table.reset_index()), ("Test", pd.DataFrame([row]))]
    return report


def _paired_groups(
    df: pd.DataFrame, value: str, group: str, pair: str, alpha: float, parametric: str
) -> Report:
    """Wilcoxon / Friedman for repeated measures, paired t only if differences look normal."""
    try:
        wide = df.pivot(index=pair, columns=group, values=value)
    except ValueError as e:
        raise ValueError(f"'{pair}' must be unique within each '{group}' level: {e}") from e
    n_before = len(wide)
    wide = wide.dropna()
    report = Report(f"{value} across {group}, paired by {pair}")
    if n_before - len(wide):
        report.notes.append(f"Dropped {n_before - len(wide)} ids without a value in every group.")
    if len(wide) < MIN_GROUP_N:
        raise ValueError(f"Only {len(wide)} complete pairs; need at least {MIN_GROUP_N}")
    cols = list(wide.columns)
    arrays = {str(c): wide[c].to_numpy(dtype=float) for c in cols}
    report.notes.append(
        "Independence between ids is assumed (design question). Within an id, values are paired."
    )

    if len(cols) == 2:
        a, b = arrays[str(cols[0])], arrays[str(cols[1])]
        diff = a - b
        norm = _normality_table({f"{cols[0]} - {cols[1]}": diff}, alpha)
        use_param = parametric == "auto" and bool(norm["normal"].all())
        if use_param:
            res = stats.ttest_rel(a, b)
            dz = float(diff.mean() / diff.std(ddof=1))
            row = _row(
                "paired_t",
                float(res.statistic),
                float(res.pvalue),
                "cohens_dz",
                dz,
                checks.bootstrap_ci(a, b, "mean", paired=True),
                "mean difference",
                n=len(diff),
            )
        else:
            res = stats.wilcoxon(a, b)
            row = _row(
                "wilcoxon_signed_rank",
                float(res.statistic),
                float(res.pvalue),
                "rank_biserial",
                checks.paired_rank_biserial(a, b),
                checks.bootstrap_ci(a, b, "median", paired=True),
                "median difference",
                n=len(diff),
            )
        report.notes.append(_why(parametric, use_param, "differences"))
        row["significant"] = row["p"] < alpha
        report.sections += [("Normality of differences", norm), ("Test", pd.DataFrame([row]))]
    else:
        norm = _normality_table(arrays, alpha)
        res = stats.friedmanchisquare(*arrays.values())
        w = checks.kendalls_w(float(res.statistic), len(wide), len(cols))
        rows = [
            _row("friedman", float(res.statistic), float(res.pvalue), "kendalls_w", w, n=len(wide))
        ]
        rows[0]["significant"] = res.pvalue < alpha
        pair_rows = [
            _row(
                "wilcoxon_signed_rank",
                *_wilcoxon(arrays[str(c1)], arrays[str(c2)]),
                "rank_biserial",
                checks.paired_rank_biserial(arrays[str(c1)], arrays[str(c2)]),
                checks.bootstrap_ci(arrays[str(c1)], arrays[str(c2)], "median", paired=True),
                "median difference",
                comparison=f"{c1} vs {c2}",
                n=len(wide),
            )
            for c1, c2 in combinations(cols, 2)
        ]
        report.sections += [
            ("Normality per condition", norm),
            ("Omnibus", pd.DataFrame(rows)),
            ("Pairwise (Holm)", _with_holm(pair_rows, alpha)),
        ]
        report.notes.append("More than 2 paired conditions: Friedman only; no parametric option.")
    return report


def _wilcoxon(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    """Wilcoxon signed-rank statistic and p-value."""
    res = stats.wilcoxon(a, b)
    return float(res.statistic), float(res.pvalue)


def _why(parametric: str, used: bool, what: str) -> str:
    """One-line explanation of why a parametric or nonparametric test was chosen."""
    if parametric == "never":
        return "parametric=never (default): nonparametric test used."
    if used:
        return f"parametric=auto: normality of {what} held, parametric test used."
    return f"parametric=auto: normality of {what} failed, staying nonparametric."


def _rates(df: pd.DataFrame, value: str, group: str) -> pd.DataFrame:
    """Share of rows where a 0/1 `value` is 1, per group, with a Wilson 95% CI."""
    rows = []
    for name, part in df.groupby(group, sort=True):
        k, n = int(part[value].sum()), len(part)
        ci = stats.binomtest(k, n).proportion_ci(method="wilson")
        rows.append({"group": name, "n": n, "rate": k / n, "ci_lo": ci.low, "ci_hi": ci.high})
    return pd.DataFrame(rows)


def groups(
    df: pd.DataFrame,
    value: str,
    group: str,
    pair: str | None,
    alpha: float,
    parametric: str,
    out_dir: Path,
    unit: str | None = None,
) -> Report:
    """Test whether `value` differs across the levels of `group` (independent or paired)."""
    _check_parametric(parametric)
    _require_columns(df, [value, group] + ([pair] if pair else []) + ([unit] if unit else []))
    missing = _missing_note(df, [value, group])
    df = df.dropna(subset=[value, group])
    binary = set(df[value].unique()) <= {0, 1} and not pair
    if (
        not pd.api.types.is_numeric_dtype(df[value])
        or pd.api.types.is_bool_dtype(df[value])
        or binary
    ):
        report = _categorical_groups(df, value, group, alpha)
        if binary:
            report.notes.append(
                f"`{value}` has only 0/1 values, so it was tested as a proportion (chi-square), "
                "not as a numeric column. Rates per group with Wilson 95% CIs are below."
            )
            report.sections.append(("Rate of 1 per group", _rates(df, value, group)))
        report.notes[:0] = missing
        return report

    if pair:
        report = _paired_groups(df, value, group, pair, alpha, parametric)
        report.notes[:0] = missing
        report.plots.append(plots.group_box(df, value, group, out_dir))
        return report

    names = sorted(df[group].unique(), key=str)
    if len(names) < 2:
        raise ValueError(f"Need at least 2 levels in '{group}', found {len(names)}")
    samples = {str(n): df.loc[df[group] == n, value].to_numpy(dtype=float) for n in names}
    small = {k: len(v) for k, v in samples.items() if len(v) < MIN_GROUP_N}
    if small:
        raise ValueError(f"Groups with fewer than {MIN_GROUP_N} observations: {small}")

    report = Report(f"{value} across {group} (independent groups)")
    report.notes += missing
    norm = _normality_table(samples, alpha)
    var = checks.equal_variance(list(samples.values()), alpha)
    report.sections.append(("Normality per group", norm))
    report.sections.append(("Equal variance (Brown-Forsythe)", pd.DataFrame([var])))
    if unit:
        report.notes += checks.independence_flags(df, unit, group)
    report.notes.append(
        "Independence cannot be tested from data. If the same user/patient/site contributes "
        "several rows, aggregate per unit or use a paired/cluster-aware method."
    )
    use_param = parametric == "auto" and bool(norm["normal"].all())
    report.notes.append(_why(parametric, use_param, "every group"))
    keys, arrays = list(samples), list(samples.values())

    if len(keys) == 2:
        a, b = arrays
        if use_param:
            res = stats.ttest_ind(a, b, equal_var=False)
            row = _row(
                "welch_t",
                float(res.statistic),
                float(res.pvalue),
                "cohens_d",
                checks.cohens_d(a, b),
                checks.bootstrap_ci(a, b, "mean"),
                f"mean diff ({keys[0]} - {keys[1]})",
                n=f"{len(a)}/{len(b)}",
            )
        else:
            res = stats.mannwhitneyu(a, b, alternative="two-sided")
            row = _row(
                "mann_whitney_u",
                float(res.statistic),
                float(res.pvalue),
                "cliffs_delta",
                checks.cliffs_delta(a, b),
                checks.bootstrap_ci(a, b, "median"),
                f"median diff ({keys[0]} - {keys[1]})",
                n=f"{len(a)}/{len(b)}",
            )
        row["significant"] = row["p"] < alpha
        report.sections.append(("Test", pd.DataFrame([row])))
        report.notes.append(
            "Mann-Whitney tests whether one group tends to be larger (stochastic dominance); "
            "it is a test of medians only if the group shapes match."
        )
    else:
        n_total = sum(len(a) for a in arrays)
        if use_param:
            if var["equal"]:
                res = stats.f_oneway(*arrays)
                row = _row(
                    "one_way_anova",
                    float(res.statistic),
                    float(res.pvalue),
                    "omega_squared",
                    checks.omega_squared(arrays),
                    n=n_total,
                )
                row["eta_squared"] = checks.eta_squared(arrays)
                tukey = stats.tukey_hsd(*arrays)
                post = [
                    _row(
                        "tukey_hsd",
                        np.nan,
                        float(tukey.pvalue[i, j]),
                        "mean_diff",
                        float(arrays[i].mean() - arrays[j].mean()),
                        comparison=f"{keys[i]} vs {keys[j]}",
                    )
                    for i, j in combinations(range(len(keys)), 2)
                ]
                post_df = pd.DataFrame(post)
                post_df["p_adj"] = post_df["p"]  # Tukey is already family-wise
                post_df["significant"] = post_df["p_adj"] < alpha
            else:
                res = stats.alexandergovern(*arrays)
                row = _row(
                    "alexander_govern",
                    float(res.statistic),
                    float(res.pvalue),
                    "omega_squared",
                    checks.omega_squared(arrays),
                    n=n_total,
                )
                post_df = _with_holm(
                    [
                        _row(
                            "welch_t",
                            float(r.statistic),
                            float(r.pvalue),
                            "cohens_d",
                            checks.cohens_d(arrays[i], arrays[j]),
                            comparison=f"{keys[i]} vs {keys[j]}",
                        )
                        for i, j in combinations(range(len(keys)), 2)
                        for r in [stats.ttest_ind(arrays[i], arrays[j], equal_var=False)]
                    ],
                    alpha,
                )
        else:
            res = stats.kruskal(*arrays)
            row = _row(
                "kruskal_wallis",
                float(res.statistic),
                float(res.pvalue),
                "epsilon_squared",
                checks.epsilon_squared(float(res.statistic), n_total),
                n=n_total,
            )
            post_df = _with_holm(
                [
                    _row(
                        "mann_whitney_u",
                        float(r.statistic),
                        float(r.pvalue),
                        "cliffs_delta",
                        checks.cliffs_delta(arrays[i], arrays[j]),
                        checks.bootstrap_ci(arrays[i], arrays[j], "median"),
                        "median difference",
                        comparison=f"{keys[i]} vs {keys[j]}",
                    )
                    for i, j in combinations(range(len(keys)), 2)
                    for r in [stats.mannwhitneyu(arrays[i], arrays[j], alternative="two-sided")]
                ],
                alpha,
            )
        row["significant"] = row["p"] < alpha
        report.sections += [
            ("Omnibus test", pd.DataFrame([row])),
            ("Pairwise comparisons", post_df),
        ]
    report.plots += [
        plots.group_box(df, value, group, out_dir),
        plots.group_qq(df, value, group, out_dir),
    ]
    return report


# --------------------------------------------------------------------------- anova


def _pretty_term(term: str, names: dict[str, str]) -> str:
    """Turn a patsy term like C(f0):C(f1) into 'a x b' using the safe-name -> column mapping."""
    return re.sub(r"C\((f\d+)\)", lambda m: names[m.group(1)], term).replace(":", " x ")


def anova(
    df: pd.DataFrame,
    value: str,
    factors: list[str],
    pair: str | None,
    alpha: float,
    parametric: str,
    out_dir: Path,
) -> Report:
    """Factorial ANOVA (one or two factors) when residual checks pass, else Kruskal per factor."""
    _check_parametric(parametric)
    if not 1 <= len(factors) <= 2:
        raise ValueError("anova supports one or two factors")
    _require_columns(df, [value, *factors] + ([pair] if pair else []))
    _require_numeric(df, value)
    used = [value, *factors] + ([pair] if pair else [])
    missing = _missing_note(df, used)
    work = df[used].dropna().copy()
    for f in factors:
        work[f] = work[f].astype(str)

    if pair:
        if len(factors) != 1:
            raise ValueError("Repeated-measures anova supports exactly one within-subject factor")
        report = _repeated_measures(work, value, factors[0], pair, alpha, parametric, out_dir)
        report.notes[:0] = missing
        return report

    # Column names never enter the formula: patsy evaluates them as Python, so use safe aliases.
    safe = {f: f"f{i}" for i, f in enumerate(factors)}
    back = {v: k for k, v in safe.items()}
    model_df = work[[value, *factors]].rename(columns={**safe, value: "y"})
    formula = "y ~ " + " * ".join(f"C({safe[f]})" for f in factors)
    fit = smf.ols(formula, data=model_df).fit()
    resid, fitted = fit.resid.to_numpy(), fit.fittedvalues.to_numpy()
    cells = [g[value].to_numpy(dtype=float) for _, g in work.groupby(factors)]
    if any(len(c) < 2 for c in cells):
        raise ValueError("Every factor-level combination needs at least 2 observations")

    norm = checks.normality(resid, alpha)
    var = checks.equal_variance(cells, alpha)
    report = Report(f"{value} ~ {' x '.join(factors)}")
    report.notes += missing
    report.sections += [
        ("Residual normality", pd.DataFrame([norm])),
        ("Equal variance across cells (Brown-Forsythe)", pd.DataFrame([var])),
    ]
    report.notes.append(
        "Independence cannot be tested from data: repeated users/sites need pair=<id> or a "
        "mixed model."
    )
    use_param = parametric == "auto" and bool(norm["normal"]) and bool(var["equal"])
    if parametric == "auto" and not use_param:
        failed = [
            n
            for n, ok in [("residual normality", norm["normal"]), ("equal variance", var["equal"])]
            if not ok
        ]
        report.notes.append(
            f"parametric=auto: {' and '.join(failed)} failed, staying nonparametric."
        )
    elif parametric == "never":
        report.notes.append("parametric=never (default): nonparametric tests used.")

    if use_param:
        table = sm.stats.anova_lm(fit, typ=2)
        resid_ss, resid_df = table.loc["Residual", "sum_sq"], table.loc["Residual", "df"]
        mse = resid_ss / resid_df
        ss_total = table["sum_sq"].sum()
        out = table.drop(index="Residual").copy()
        out["partial_eta_sq"] = out["sum_sq"] / (out["sum_sq"] + resid_ss)
        out["omega_sq"] = ((out["sum_sq"] - out["df"] * mse) / (ss_total + mse)).clip(lower=0)
        out.index = [_pretty_term(t, back) for t in out.index]
        out = out.rename(columns={"PR(>F)": "p"}).reset_index(names="term")
        out["significant"] = out["p"] < alpha
        report.sections.append(("ANOVA (type II)", out))
        if len(factors) == 2 and bool(
            out.loc[out["term"].str.contains(" x "), "significant"].any()
        ):
            report.notes.append(
                "Interaction is significant: read main effects with care and look at the "
                "interaction plot."
            )
        for f in factors:
            if bool(out.loc[out["term"] == f, "significant"].any()):
                report.sections.append((f"Tukey HSD: {f}", _tukey(work, value, f)))
    else:
        rows = []
        for f in factors:
            arrays = [g[value].to_numpy(dtype=float) for _, g in work.groupby(f)]
            res = stats.kruskal(*arrays)
            rows.append(
                _row(
                    "kruskal_wallis",
                    float(res.statistic),
                    float(res.pvalue),
                    "epsilon_squared",
                    checks.epsilon_squared(float(res.statistic), len(work)),
                    term=f,
                    n=len(work),
                )
            )
        report.sections.append(("Kruskal-Wallis per factor (Holm)", _with_holm(rows, alpha)))
        if len(factors) == 2:
            report.notes.append(
                "Interactions are not tested in the nonparametric branch. Use the aligned rank "
                "transform (ART), or try a transform of the value so the ANOVA checks pass."
            )

    report.plots.append(plots.residual_diagnostics(fitted, resid, value, out_dir))
    report.plots.append(plots.group_box(work, value, factors[0], out_dir))
    if len(factors) == 2:
        report.plots.append(plots.interaction_plot(work, value, factors[0], factors[1], out_dir))
    return report


def _tukey(work: pd.DataFrame, value: str, factor: str) -> pd.DataFrame:
    """Pairwise Tukey HSD for one factor."""
    names = sorted(work[factor].unique())
    arrays = [work.loc[work[factor] == n, value].to_numpy(dtype=float) for n in names]
    res = stats.tukey_hsd(*arrays)
    rows = [
        {
            "comparison": f"{names[i]} vs {names[j]}",
            "mean_diff": float(arrays[i].mean() - arrays[j].mean()),
            "p_adj": float(res.pvalue[i, j]),
        }
        for i, j in combinations(range(len(names)), 2)
    ]
    return pd.DataFrame(rows)


def _repeated_measures(
    work: pd.DataFrame,
    value: str,
    factor: str,
    pair: str,
    alpha: float,
    parametric: str,
    out_dir: Path,
) -> Report:
    """Repeated-measures ANOVA when the within-subject residuals look normal, else Friedman."""
    wide_all = work.pivot(index=pair, columns=factor, values=value)
    wide = wide_all.dropna()
    if len(wide) < MIN_GROUP_N:
        raise ValueError(f"Only {len(wide)} complete subjects; need at least {MIN_GROUP_N}")
    n_incomplete = len(wide_all) - len(wide)
    incomplete = (
        [f"Excluded {n_incomplete} of {len(wide_all)} ids missing a value at a '{factor}' level."]
        if n_incomplete
        else []
    )
    interaction_resid = (
        wide.sub(wide.mean(axis=1), axis=0).sub(wide.mean(axis=0), axis=1) + wide.to_numpy().mean()
    )
    norm = checks.normality(interaction_resid.to_numpy().ravel(), alpha)
    if parametric == "auto" and norm["normal"]:
        long = wide.reset_index().melt(id_vars=pair, var_name=factor, value_name=value)
        table = AnovaRM(long, value, pair, within=[factor]).fit().anova_table
        table = table.reset_index(names="term").rename(columns={"Pr > F": "p"})
        table["significant"] = table["p"] < alpha
        report = Report(f"{value} ~ {factor}, repeated measures on {pair}")
        report.sections += [("Residual normality", pd.DataFrame([norm])), ("RM ANOVA", table)]
        report.notes += incomplete
        report.notes.append(
            "Sphericity was not tested and no Greenhouse-Geisser correction applied."
        )
        return report
    report = _paired_groups(work, value, factor, pair, alpha, "never")
    report.notes += incomplete
    report.notes.append(
        "Residual normality failed or parametric=never: Friedman / Wilcoxon replaces RM ANOVA."
    )
    report.plots.append(plots.group_box(work, value, factor, out_dir))
    return report


# --------------------------------------------------------------------------- correlate


def _is_numeric(s: pd.Series) -> bool:
    """True for numeric non-boolean columns."""
    return pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s)


def _fisher_ci(r: float, n: int) -> tuple[float, float]:
    """95% CI for a Pearson r via the Fisher z transform."""
    z, se = np.arctanh(r), 1 / np.sqrt(n - 3)
    return float(np.tanh(z - 1.96 * se)), float(np.tanh(z + 1.96 * se))


def _boot_corr_ci(x: np.ndarray, y: np.ndarray, fn: str, n_boot: int = 1000) -> tuple[float, float]:
    """Seeded bootstrap 95% CI of a rank correlation."""
    rng = np.random.default_rng(0)
    corr = stats.spearmanr if fn == "spearman" else stats.kendalltau
    draws = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(x), len(x))
        draws.append(corr(x[idx], y[idx]).statistic)
    lo, hi = np.nanpercentile(draws, [2.5, 97.5])
    return float(lo), float(hi)


def _associate(
    df: pd.DataFrame, x: str, y: str, parametric: str, alpha: float
) -> dict[str, object]:
    """Association between two columns, with the test chosen from their types."""
    d = df[[x, y]].dropna()
    n = len(d)
    if n < MIN_GROUP_N:
        raise ValueError(f"Only {n} complete rows for ({x}, {y}); need at least {MIN_GROUP_N}")
    nx, ny = _is_numeric(d[x]), _is_numeric(d[y])
    if nx and ny:
        xv, yv = d[x].to_numpy(dtype=float), d[y].to_numpy(dtype=float)
        if np.ptp(xv) == 0 or np.ptp(yv) == 0:
            raise ValueError(f"Constant column in ({x}, {y}); correlation is undefined")
        if (
            parametric == "auto"
            and checks.normality(xv, alpha)["normal"]
            and checks.normality(yv, alpha)["normal"]
        ):
            res = stats.pearsonr(xv, yv)
            r = float(res.statistic)
            return _row(
                "pearson", r, float(res.pvalue), "r", r, _fisher_ci(r, n), "r", x=x, y=y, n=n
            )
        many_ties = min(d[x].nunique(), d[y].nunique()) / n < 0.5
        if n < 30 or many_ties:
            res = stats.kendalltau(xv, yv)
            return _row(
                "kendall",
                float(res.statistic),
                float(res.pvalue),
                "tau",
                float(res.statistic),
                _boot_corr_ci(xv, yv, "kendall"),
                "tau",
                x=x,
                y=y,
                n=n,
            )
        res = stats.spearmanr(xv, yv)
        return _row(
            "spearman",
            float(res.statistic),
            float(res.pvalue),
            "rho",
            float(res.statistic),
            _boot_corr_ci(xv, yv, "spearman"),
            "rho",
            x=x,
            y=y,
            n=n,
        )
    if not nx and not ny:
        table = pd.crosstab(d[x], d[y])
        if table.shape[0] < 2 or table.shape[1] < 2:
            raise ValueError(f"Need at least 2 levels in both ({x}, {y})")
        if (
            table.shape == (2, 2)
            and stats.chi2_contingency(table).expected_freq.min() < SPARSE_EXPECTED
        ):
            res = stats.fisher_exact(table)
            return _row(
                "fisher_exact",
                float(res.statistic),
                float(res.pvalue),
                "cramers_v",
                checks.cramers_v(table),
                x=x,
                y=y,
                n=n,
            )
        res = stats.chi2_contingency(table)
        return _row(
            "chi2",
            float(res.statistic),
            float(res.pvalue),
            "cramers_v",
            checks.cramers_v(table),
            x=x,
            y=y,
            n=n,
        )
    cat, num = (x, y) if not nx else (y, x)
    arrays = [g.to_numpy(dtype=float) for _, g in d[num].groupby(d[cat])]
    if len(arrays) < 2:
        raise ValueError(f"Need at least 2 levels in '{cat}'")
    res = stats.kruskal(*arrays)
    return _row(
        "kruskal_wallis",
        float(res.statistic),
        float(res.pvalue),
        "correlation_ratio",
        checks.correlation_ratio(d[cat], d[num]),
        x=cat,
        y=num,
        n=n,
    )


def correlate(
    df: pd.DataFrame,
    cols: list[str],
    target: str | None,
    alpha: float,
    parametric: str,
    out_dir: Path,
) -> Report:
    """Association between columns (all pairs, or each column vs a target), Holm-corrected."""
    _check_parametric(parametric)
    _require_columns(df, cols + ([target] if target else []))
    if target:
        pairs = [(c, target) for c in cols if c != target]
    else:
        pairs = list(combinations(cols, 2))
    if not pairs:
        raise ValueError("No column pairs to test; pass at least 2 columns or a target")
    table = _with_holm([_associate(df, x, y, parametric, alpha) for x, y in pairs], alpha)
    front = [
        "x",
        "y",
        "n",
        "test",
        "statistic",
        "effect_size",
        "effect",
        "ci_lo",
        "ci_hi",
        "p",
        "p_adj",
        "significant",
    ]
    table = table[front].sort_values("p_adj")

    report = Report("Association tests" + (f" vs target '{target}'" if target else ""))
    report.sections.append(("Results (sorted by adjusted p)", table))
    dropped = {f"{x}~{y}": len(df) - len(df[[x, y]].dropna()) for x, y in pairs}
    if any(dropped.values()):
        worst = max(dropped, key=lambda k: dropped[k])
        report.notes.append(
            f"Pairwise deletion: {sum(1 for v in dropped.values() if v)} of {len(pairs)} pairs "
            f"excluded rows with a missing value (up to {dropped[worst]} of {len(df)}, for "
            f"{worst}). n differs by pair; see the n column. Missingness may not be random."
        )
    report.notes += [
        "Rank correlations (Spearman/Kendall) measure monotone association and are robust to "
        "outliers; Pearson is used only with parametric=auto and both columns passing normality.",
        "Categorical vs numeric uses Kruskal-Wallis with the correlation ratio; categorical pairs "
        "use chi-square/Fisher with Cramer's V.",
        "Association is not causation, and a significant weak effect at large n is rarely useful: "
        "look at the effect size and CI.",
    ]
    num_cols = [
        c for c in dict.fromkeys([*cols, *([target] if target else [])]) if _is_numeric(df[c])
    ]
    if len(num_cols) >= 2:
        report.plots.append(plots.corr_heatmap(df[num_cols].corr(method="spearman"), out_dir))
    num_pairs = table[table["test"].isin(["pearson", "spearman", "kendall"])]
    top = num_pairs.reindex(num_pairs["effect"].abs().sort_values(ascending=False).index).head(3)
    for _, r in top.iterrows():
        report.plots.append(plots.scatter(df, str(r["x"]), str(r["y"]), out_dir))
    return report


# --------------------------------------------------------------------------- models


def models(
    scores: pd.DataFrame | None,
    preds: pd.DataFrame | None,
    truth: str,
    alpha: float,
    parametric: str,
    test_train_ratio: float | None,
    out_dir: Path,
) -> Report:
    """Compare models on per-fold scores (paired) and/or test predictions (McNemar)."""
    _check_parametric(parametric)
    if scores is None and preds is None:
        raise ValueError("Pass per-fold scores, predictions, or both")
    report = Report("Model comparison")

    if scores is not None:
        report.notes += _missing_note(scores, list(scores.columns), "folds")
        scores = scores.dropna()
        if scores.shape[1] < 2:
            raise ValueError("Scores need one column per model, at least 2 models")
        if len(scores) < MIN_GROUP_N:
            raise ValueError(f"Only {len(scores)} folds; need at least {MIN_GROUP_N}")
        if parametric == "auto" and test_train_ratio is None:
            raise ValueError(
                "parametric=auto needs --test-train-ratio (test size / train size per fold, "
                "e.g. 0.25 for 5-fold CV) for the Nadeau-Bengio correction"
            )
        names = list(scores.columns)
        if len(names) > 2:
            res = stats.friedmanchisquare(*[scores[c].to_numpy() for c in names])
            omni = _row(
                "friedman",
                float(res.statistic),
                float(res.pvalue),
                "kendalls_w",
                checks.kendalls_w(float(res.statistic), len(scores), len(names)),
                n=len(scores),
            )
            omni["significant"] = res.pvalue < alpha
            report.sections.append(("Omnibus across models", pd.DataFrame([omni])))
        rows = []
        for a, b in combinations(names, 2):
            xa, xb = scores[a].to_numpy(dtype=float), scores[b].to_numpy(dtype=float)
            d = xa - xb
            n = len(d)
            use_param = (
                parametric == "auto"
                and np.ptp(d) > 0
                and bool(checks.normality(d, alpha)["normal"])
            )
            if use_param and test_train_ratio is not None:
                t = d.mean() / np.sqrt((1 / n + test_train_ratio) * d.var(ddof=1))
                p = float(2 * stats.t.sf(abs(t), n - 1))
                row = _row(
                    "nadeau_bengio_t",
                    float(t),
                    p,
                    "mean_diff",
                    float(d.mean()),
                    checks.bootstrap_ci(xa, xb, "mean", paired=True),
                    "mean difference",
                    comparison=f"{a} vs {b}",
                    n=n,
                )
            else:
                if not np.any(d != 0):
                    raise ValueError(f"Models '{a}' and '{b}' have identical scores on every fold")
                stat, p = _wilcoxon(xa, xb)
                row = _row(
                    "wilcoxon_signed_rank",
                    stat,
                    p,
                    "rank_biserial",
                    checks.paired_rank_biserial(xa, xb),
                    checks.bootstrap_ci(xa, xb, "median", paired=True),
                    "median difference",
                    comparison=f"{a} vs {b}",
                    n=n,
                )
                if 2.0 ** (1 - int(np.sum(d != 0))) >= alpha:
                    report.notes.append(
                        f"{a} vs {b}: with {int(np.sum(d != 0))} non-tied folds the smallest "
                        f"possible two-sided Wilcoxon p is {2.0 ** (1 - int(np.sum(d != 0))):.3g}, "
                        f"which cannot reach alpha={alpha}. Use repeated CV for more paired scores."
                    )
            rows.append(row)
        report.sections.append(("Pairwise on per-fold scores (Holm)", _with_holm(rows, alpha)))
        report.notes.append(
            "CV folds share training data, so scores are not independent. An uncorrected paired "
            "t-test on them is anti-conservative; this is why Wilcoxon or Nadeau-Bengio is used."
        )
        report.plots.append(plots.fold_scores(scores, out_dir))

    if preds is not None:
        if truth not in preds.columns:
            raise ValueError(f"Truth column '{truth}' not in predictions: {list(preds.columns)}")
        report.notes += _missing_note(preds, list(preds.columns))
        preds = preds.dropna()
        model_cols = [c for c in preds.columns if c != truth]
        if len(model_cols) < 2:
            raise ValueError("Predictions need one column per model, at least 2 models")
        correct = {c: (preds[c] == preds[truth]).to_numpy() for c in model_cols}
        rows = []
        for a, b in combinations(model_cols, 2):
            only_a, only_b = (
                int(np.sum(correct[a] & ~correct[b])),
                int(np.sum(~correct[a] & correct[b])),
            )
            disc = only_a + only_b
            p = float(stats.binomtest(only_a, disc, 0.5).pvalue) if disc else 1.0
            rows.append(
                _row(
                    "mcnemar_exact",
                    float(only_a - only_b),
                    p,
                    "accuracy_diff",
                    float(correct[a].mean() - correct[b].mean()),
                    comparison=f"{a} vs {b}",
                    n=len(preds),
                    discordant=disc,
                )
            )
        report.sections.append(("McNemar on test predictions (Holm)", _with_holm(rows, alpha)))
        report.notes.append(
            "McNemar uses one test set and ignores training variance: it says the two models "
            "differ on this sample, not that one learner is better in general."
        )
    return report


# --------------------------------------------------------------------------- CLI


def _build_parser() -> argparse.ArgumentParser:
    """Argument parser with one subcommand per mode."""
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="mode", required=True)

    def common(sp: argparse.ArgumentParser) -> None:
        sp.add_argument("--alpha", type=float, default=0.05)
        sp.add_argument("--parametric", choices=PARAMETRIC_MODES, default="never")
        sp.add_argument("--out", type=Path, default=None, help="plot directory")

    d = sub.add_parser("distribution")
    d.add_argument("path")
    d.add_argument("--cols", nargs="+", required=True)
    d.add_argument("--fit", nargs="*", default=[], help="scipy.stats families, e.g. norm lognorm")
    d.add_argument("--alpha", type=float, default=0.05)
    d.add_argument("--out", type=Path, default=None)

    g = sub.add_parser("groups")
    g.add_argument("path")
    g.add_argument("--value", required=True)
    g.add_argument("--group", required=True)
    g.add_argument("--pair", default=None, help="id column for paired / repeated measures")
    g.add_argument(
        "--unit", default=None, help="unit id column, used only to flag non-independence"
    )
    common(g)

    a = sub.add_parser("anova")
    a.add_argument("path")
    a.add_argument("--value", required=True)
    a.add_argument("--factors", nargs="+", required=True)
    a.add_argument("--pair", default=None)
    common(a)

    c = sub.add_parser("correlate")
    c.add_argument("path")
    c.add_argument("--cols", nargs="+", required=True)
    c.add_argument("--target", default=None)
    common(c)

    m = sub.add_parser("models")
    m.add_argument("scores", nargs="?", default=None, help="per-fold scores, one column per model")
    m.add_argument("--preds", default=None, help="test predictions: truth column + one per model")
    m.add_argument("--truth", default="y_true")
    m.add_argument("--test-train-ratio", type=float, default=None)
    common(m)
    return p


def main(argv: list[str] | None = None) -> None:
    """Run the requested mode and print its report."""
    args = _build_parser().parse_args(argv)
    out = args.out or Path("reports/stat_test") / args.mode
    if args.mode == "models":
        report = models(
            load_table(args.scores) if args.scores else None,
            load_table(args.preds) if args.preds else None,
            args.truth,
            args.alpha,
            args.parametric,
            args.test_train_ratio,
            out,
        )
    else:
        df = load_table(args.path)
        if args.mode == "distribution":
            report = distribution(df, args.cols, args.fit, args.alpha, out)
        elif args.mode == "groups":
            report = groups(
                df, args.value, args.group, args.pair, args.alpha, args.parametric, out, args.unit
            )
        elif args.mode == "anova":
            report = anova(
                df, args.value, args.factors, args.pair, args.alpha, args.parametric, out
            )
        else:
            report = correlate(df, args.cols, args.target, args.alpha, args.parametric, out)
    print(render(report))


if __name__ == "__main__":
    main()
