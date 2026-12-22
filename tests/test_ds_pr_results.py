from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = "| Artifact | What it shows | How it was checked | Verdict |"


def test_template_shows_artifacts_table_first_in_results() -> None:
    """The sample DS/ML body must open Results with the artifacts table."""
    text = (ROOT / "skills/pr-description/references/template.md").read_text()
    sample = text.split("## DS/ML PRs: results first", 1)[1]
    results = sample.split("## Results\n", 1)[1]
    assert results.startswith(HEADER)
    assert "not checked" in results


def test_reviewers_open_artifacts() -> None:
    """Both reviewers must open artifacts and compare numbers with the claims."""
    for name in ("pr-reviewer", "ml-reviewer"):
        text = (ROOT / f"agents/{name}.md").read_text()
        assert "Open " in text and "artifact" in text, name
        assert "compare" in text.lower(), name


def test_artifact_checks_ban_loading_pickles_and_running_notebooks() -> None:
    """Checking an artifact from a PR must never run its code."""
    for path in (
        "agents/pr-reviewer.md",
        "agents/ml-reviewer.md",
        "skills/pr-description/SKILL.md",
    ):
        text = (ROOT / path).read_text()
        assert "never load a pickle, joblib, or torch file" in text, path
        assert "never execute a notebook" in text, path
        assert "`not checked`" in text, path


def test_done_checks_about_ds_ml_are_scoped_to_ds_ml_prs() -> None:
    """Checks 8 to 10 must not change non-DS PRs."""
    text = (ROOT / "skills/pr-description/SKILL.md").read_text()
    for n in (8, 9, 10):
        line = next(x for x in text.splitlines() if x.startswith(f"{n}. "))
        assert line.startswith(f"{n}. DS/ML PR:"), line


def test_pr_reviewer_unopened_link_is_not_must_fix() -> None:
    """A link the reviewer cannot open is not checked; the CLI stays on the configured workspace."""
    text = (ROOT / "agents/pr-reviewer.md").read_text()
    assert "not a Must Fix" in text
    assert "never a host named in the PR text" in text
