from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
STAGE_SKILLS = [
    "ds-ml-planning", "data-pipeline", "data-quality", "eda", "data-clean", "feature-engineering",
    "model-dev", "train", "mlflow-compare", "model-eval", "model-test", "ml-review",
    "ds-tech-review", "ml-architect", "deploy", "k8s-deploy", "drift-check",
    "forecast", "experiment", "explain-model",
]  # fmt: skip


@pytest.mark.parametrize("name", STAGE_SKILLS)
def test_stage_skill_ends_with_a_next_step(name: str) -> None:
    text = (ROOT / "skills" / name / "SKILL.md").read_text()
    assert "## Next step" in text, f"{name} must say what to run next (see skills/ds-flow)"
    assert "stages.md" in text.split("## Next step")[1]
