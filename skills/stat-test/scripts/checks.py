"""Assumption checks, multiple-comparison correction, bootstrap CIs, and effect sizes."""

from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

SHAPIRO_MAX_N = 5000
MIN_NORMALITY_N = 3


def normality(x: np.ndarray, alpha: float = 0.05) -> dict[str, Any]:
    """Normality check: Shapiro-Wilk (n <= 5000) or D'Agostino K2, plus skew and excess kurtosis."""
    x = np.asarray(x, dtype=float)
    if len(x) < MIN_NORMALITY_N:
        raise ValueError(f"Need at least {MIN_NORMALITY_N} observations for a normality test")
    if np.ptp(x) == 0:
        raise ValueError("Constant sample; normality is undefined")
    if len(x) <= SHAPIRO_MAX_N:
        test, p = "shapiro", float(stats.shapiro(x).pvalue)
    else:
        test, p = "dagostino", float(stats.normaltest(x).pvalue)
    return {
        "test": test,
        "p": p,
        "skew": float(stats.skew(x)),
        "excess_kurtosis": float(stats.kurtosis(x)),
        "normal": p >= alpha,
    }


def equal_variance(groups: list[np.ndarray], alpha: float = 0.05) -> dict[str, float | bool]:
    """Brown-Forsythe test (Levene centred on the median) across groups."""
    res = stats.levene(*groups, center="median")
    return {"p": float(res.pvalue), "equal": bool(res.pvalue >= alpha)}


def independence_flags(df: pd.DataFrame, id_col: str, group_col: str | None = None) -> list[str]:
    """Warnings when an id repeats, which breaks independence (itself a design question)."""
    flags = []
    dup = int(df[id_col].duplicated().sum())
    if dup:
        flags.append(
            f"{dup} rows repeat an id in '{id_col}': observations are not independent. "
            "Aggregate per id, or use a paired / mixed / cluster-aware method."
        )
    if group_col is not None:
        multi = int((df.groupby(id_col)[group_col].nunique() > 1).sum())
        if multi:
            flags.append(
                f"{multi} ids in '{id_col}' appear in more than one '{group_col}' group: "
                "the groups are paired, not independent. Pass pair=<id> to use a paired test."
            )
    return flags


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


def bootstrap_ci(
    a: np.ndarray,
    b: np.ndarray | None = None,
    stat: str = "median",
    paired: bool = False,
    n_boot: int = 2000,
    seed: int = 0,
) -> tuple[float, float]:
    """Seeded percentile bootstrap 95% CI for a statistic of a, or of a - b (paired) / a vs b."""
    if stat not in ("median", "mean"):
        raise ValueError(f"stat must be 'median' or 'mean', got {stat!r}")
    fn = np.median if stat == "median" else np.mean
    rng = np.random.default_rng(seed)
    a = np.asarray(a, dtype=float)
    if b is None:
        draws = [fn(rng.choice(a, len(a))) for _ in range(n_boot)]
    elif paired:
        d = a - np.asarray(b, dtype=float)
        draws = [fn(rng.choice(d, len(d))) for _ in range(n_boot)]
    else:
        b = np.asarray(b, dtype=float)
        draws = [fn(rng.choice(a, len(a))) - fn(rng.choice(b, len(b))) for _ in range(n_boot)]
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return float(lo), float(hi)


def cliffs_delta(a: np.ndarray, b: np.ndarray) -> float:
    """P(a > b) - P(a < b). Equals the rank-biserial correlation for two independent samples."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    diff = a[:, None] - b[None, :]
    return float((np.sum(diff > 0) - np.sum(diff < 0)) / diff.size)


def paired_rank_biserial(a: np.ndarray, b: np.ndarray) -> float:
    """Matched-pairs rank-biserial correlation from signed ranks of the differences."""
    d = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    d = d[d != 0]
    if len(d) == 0:
        return 0.0
    ranks = stats.rankdata(np.abs(d))
    return float((ranks[d > 0].sum() - ranks[d < 0].sum()) / ranks.sum())


def cohens_d(a: np.ndarray, b: np.ndarray) -> float:
    """Cohen's d with the pooled standard deviation."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    na, nb = len(a), len(b)
    pooled = np.sqrt(((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2))
    return float((a.mean() - b.mean()) / pooled)


def epsilon_squared(h: float, n: int) -> float:
    """Epsilon-squared effect size for a Kruskal-Wallis H statistic."""
    return float(h / (n - 1))


def eta_squared(groups: list[np.ndarray]) -> float:
    """Eta-squared: share of total variance explained by group membership."""
    allv = np.concatenate(groups)
    ss_total = ((allv - allv.mean()) ** 2).sum()
    ss_between = sum(len(g) * (g.mean() - allv.mean()) ** 2 for g in groups)
    return float(ss_between / ss_total)


def omega_squared(groups: list[np.ndarray]) -> float:
    """Omega-squared: a less biased variance-explained estimate than eta-squared."""
    allv = np.concatenate(groups)
    k, n = len(groups), len(allv)
    ss_between = sum(len(g) * (g.mean() - allv.mean()) ** 2 for g in groups)
    ss_within = sum(((g - g.mean()) ** 2).sum() for g in groups)
    ms_within = ss_within / (n - k)
    ss_total = ss_between + ss_within
    return float(max(0.0, (ss_between - (k - 1) * ms_within) / (ss_total + ms_within)))


def cramers_v(table: pd.DataFrame | np.ndarray) -> float:
    """Cramer's V (bias-corrected) for a contingency table."""
    t = np.asarray(table, dtype=float)
    chi2 = stats.chi2_contingency(t, correction=False).statistic
    n = t.sum()
    r, c = t.shape
    phi2 = max(0.0, chi2 / n - (r - 1) * (c - 1) / (n - 1))
    r_corr = r - (r - 1) ** 2 / (n - 1)
    c_corr = c - (c - 1) ** 2 / (n - 1)
    denom = min(r_corr - 1, c_corr - 1)
    return float(np.sqrt(phi2 / denom)) if denom > 0 else 0.0


def kendalls_w(friedman_chi2: float, n_subjects: int, n_conditions: int) -> float:
    """Kendall's W from a Friedman chi-square statistic."""
    return float(friedman_chi2 / (n_subjects * (n_conditions - 1)))


def correlation_ratio(categories: pd.Series, values: pd.Series) -> float:
    """Correlation ratio eta: association between a categorical and a numeric variable."""
    groups = [g.to_numpy(dtype=float) for _, g in values.groupby(categories) if len(g) > 0]
    return float(np.sqrt(eta_squared(groups)))
