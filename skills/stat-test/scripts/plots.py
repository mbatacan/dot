"""Diagnostic plots for /stat-test. Every function saves a PNG and returns its path."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

DPI = 110


def _save(fig: plt.Figure, out_dir: Path, name: str) -> str:
    """Save a figure under out_dir, close it, and return the path."""
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.png"
    fig.tight_layout()
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return str(path)


def hist_qq(x: np.ndarray, label: str, out_dir: Path) -> str:
    """Histogram with KDE next to a normal Q-Q plot for one numeric column."""
    fig, (ax_h, ax_q) = plt.subplots(1, 2, figsize=(9, 3.6))
    ax_h.hist(x, bins="auto", density=True, alpha=0.6)
    if len(x) > 1 and np.ptp(x) > 0:
        grid = np.linspace(x.min(), x.max(), 200)
        ax_h.plot(grid, stats.gaussian_kde(x)(grid))
    ax_h.set_title(f"{label}: distribution")
    stats.probplot(x, dist="norm", plot=ax_q)
    ax_q.set_title(f"{label}: normal Q-Q")
    return _save(fig, out_dir, f"dist_{label}")


def group_box(df: pd.DataFrame, value: str, group: str, out_dir: Path) -> str:
    """Box plot of value by group with the raw points overlaid."""
    names = sorted(df[group].dropna().unique(), key=str)
    data = [df.loc[df[group] == n, value].dropna().to_numpy() for n in names]
    fig, ax = plt.subplots(figsize=(max(4, 1.1 * len(names) + 2), 3.8))
    ax.boxplot(data, tick_labels=[str(n) for n in names], showfliers=False)
    rng = np.random.default_rng(0)
    for i, d in enumerate(data, start=1):
        ax.scatter(i + rng.uniform(-0.15, 0.15, len(d)), d, s=6, alpha=0.3)
    ax.set_title(f"{value} by {group}")
    return _save(fig, out_dir, f"box_{value}_by_{group}")


def group_qq(df: pd.DataFrame, value: str, group: str, out_dir: Path) -> str:
    """Normal Q-Q plot per group, one panel each."""
    names = sorted(df[group].dropna().unique(), key=str)
    fig, axes = plt.subplots(1, len(names), figsize=(3.2 * len(names), 3.4), squeeze=False)
    for ax, n in zip(axes[0], names, strict=True):
        stats.probplot(df.loc[df[group] == n, value].dropna().to_numpy(), dist="norm", plot=ax)
        ax.set_title(str(n))
    return _save(fig, out_dir, f"qq_{value}_by_{group}")


def residual_diagnostics(fitted: np.ndarray, resid: np.ndarray, label: str, out_dir: Path) -> str:
    """Residuals vs fitted (variance, nonlinearity) beside a residual Q-Q plot (normality)."""
    fig, (ax_r, ax_q) = plt.subplots(1, 2, figsize=(9, 3.6))
    ax_r.scatter(fitted, resid, s=8, alpha=0.5)
    ax_r.axhline(0, color="k", lw=0.8)
    ax_r.set_xlabel("fitted")
    ax_r.set_ylabel("residual")
    ax_r.set_title("Residuals vs fitted")
    stats.probplot(resid, dist="norm", plot=ax_q)
    ax_q.set_title("Residual Q-Q")
    return _save(fig, out_dir, f"resid_{label}")


def interaction_plot(df: pd.DataFrame, value: str, a: str, b: str, out_dir: Path) -> str:
    """Mean of value per level of a, one line per level of b. Non-parallel means interaction."""
    means = df.groupby([a, b])[value].mean().unstack(b)
    fig, ax = plt.subplots(figsize=(5, 3.6))
    for col in means.columns:
        ax.plot([str(i) for i in means.index], means[col], marker="o", label=str(col))
    ax.set_xlabel(a)
    ax.set_ylabel(f"mean {value}")
    ax.legend(title=b)
    ax.set_title(f"Interaction: {a} x {b}")
    return _save(fig, out_dir, f"interaction_{value}_{a}_{b}")


def corr_heatmap(corr: pd.DataFrame, out_dir: Path) -> str:
    """Annotated heatmap of a correlation matrix."""
    n = len(corr)
    fig, ax = plt.subplots(figsize=(max(4, 0.7 * n + 2), max(3.5, 0.7 * n + 1.5)))
    im = ax.imshow(corr.to_numpy(), vmin=-1, vmax=1, cmap="coolwarm")
    ax.set_xticks(range(n), corr.columns, rotation=60, ha="right")
    ax.set_yticks(range(n), corr.index)
    for i in range(n):
        for j in range(n):
            ax.text(j, i, f"{corr.iat[i, j]:.2f}", ha="center", va="center", fontsize=7)
    fig.colorbar(im, ax=ax)
    ax.set_title("Spearman correlation")
    return _save(fig, out_dir, "corr_heatmap")


def scatter(df: pd.DataFrame, x: str, y: str, out_dir: Path) -> str:
    """Scatter plot of two numeric columns."""
    fig, ax = plt.subplots(figsize=(4.2, 3.8))
    ax.scatter(df[x], df[y], s=8, alpha=0.4)
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    ax.set_title(f"{y} vs {x}")
    return _save(fig, out_dir, f"scatter_{x}_{y}")


def fold_scores(scores: pd.DataFrame, out_dir: Path) -> str:
    """One line per model across folds, to show whether a model wins consistently."""
    fig, ax = plt.subplots(figsize=(5.5, 3.8))
    for col in scores.columns:
        ax.plot(range(1, len(scores) + 1), scores[col], marker="o", label=str(col))
    ax.set_xlabel("fold")
    ax.set_ylabel("score")
    ax.legend()
    ax.set_title("Per-fold scores")
    return _save(fig, out_dir, "fold_scores")
