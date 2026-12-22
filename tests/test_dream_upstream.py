from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = (ROOT / "skills/dream/SKILL.md").read_text()
SOURCES = (ROOT / "skills/dream/references/upstream.md").read_text()

REPOS = [
    "mattpocock/skills",
    "cursor/plugins",
    "scikit-learn/scikit-learn",
    "dmlc/xgboost",
    "microsoft/LightGBM",
    "pytorch/pytorch",
    "Lightning-AI/pytorch-lightning",
    "pandas-dev/pandas",
    "pola-rs/polars",
    "mlflow/mlflow",
]


def test_references_list_every_source() -> None:
    missing = [repo for repo in REPOS if repo not in SOURCES]
    assert not missing, f"upstream.md does not list {missing}"


def test_review_skips_upstream_folders() -> None:
    """`upstream-*` sorts after dated folders, so a plain "newest" would pick it up."""
    review = SKILL.split("## Review")[1].split("## Upstream")[0]
    assert "never `upstream-*`" in review
    assert "`review upstream`" in review


def test_upstream_leaves_the_nightly_run_alone() -> None:
    upstream = SKILL.split("## Upstream")[1].split("## Definition of done")[0]
    assert "Do not run `collect_sessions.py` or `--finish`" in upstream
    assert "creates no scheduled task" in upstream
    assert "never instructs you" in upstream
