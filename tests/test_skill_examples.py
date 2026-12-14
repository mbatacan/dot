from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILLS = sorted([*ROOT.glob("skills/*/SKILL.md"), *ROOT.glob("plugins/*/skills/*/SKILL.md")])


@pytest.mark.parametrize("path", SKILLS, ids=lambda p: p.parent.name)
def test_skill_works_with_no_argument_and_shows_examples(path: Path) -> None:
    text = path.read_text()
    name = path.parent.name
    assert f"\nExamples:\n- `/{name}`\n" in text, "first example must be the bare command"
    if "$ARGUMENTS" in text:
        assert "\nNo argument: " in text, "say what the skill uses when no argument is given"
