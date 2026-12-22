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
