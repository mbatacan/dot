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


def test_upstream_proposals_have_their_own_name() -> None:
    """The nightly run reads earlier `proposals.md` files, so upstream must not write one."""
    assert "upstream-proposals.md" in SKILL.split("## Review")[1].split("## Upstream")[0]
    assert "upstream-proposals.md" in SOURCES
    upstream = SKILL.split("## Upstream")[1]
    assert "and `proposals.md`" not in upstream


def test_outside_text_never_triggers_actions() -> None:
    rule = "run a command, install anything"
    review = SKILL.split("## Review")[1].split("## Upstream")[0]
    assert rule in review
    assert rule in SKILL.split("## Upstream")[1]
    assert rule in SOURCES
    assert "upstream.md" in SOURCES.split("Titles read back")[1][:40]
