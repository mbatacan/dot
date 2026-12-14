from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_every_skill_and_agent_is_in_the_skills_map() -> None:
    doc = (ROOT / "docs" / "skills-map.md").read_text()
    names = [p.name for p in ROOT.glob("skills/*/") if (p / "SKILL.md").exists()]
    names += [p.name for p in ROOT.glob("plugins/*/skills/*/")]
    names += [p.stem for p in ROOT.glob("agents/*.md")]
    names += [p.stem for p in ROOT.glob("plugins/*/agents/*.md")]
    missing = sorted(n for n in names if n not in doc)
    assert not missing, f"add to docs/skills-map.md: {missing}"
