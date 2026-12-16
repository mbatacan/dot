import re
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
WITH_DONE = (
    "ds-ml-planning data-clean feature-engineering model-dev model-eval deploy ds-tech-review "
    "pr-description eda data-quality model-test train mlflow-compare "
    "forecast experiment explain-model"
).split()


def test_key_skills_have_five_to_ten_numbered_checks() -> None:
    """Skills others consume must say what done means, in checks you can run."""
    for name in WITH_DONE:
        text = (SKILLS / name / "SKILL.md").read_text()
        assert "## Definition of done" in text, f"{name}: add a '## Definition of done' section"
        section = text.split("## Definition of done", 1)[1]
        checks = re.findall(r"^\d+\. ", section, flags=re.M)
        assert 5 <= len(checks) <= 10, f"{name}: {len(checks)} checks, want 5 to 10"
