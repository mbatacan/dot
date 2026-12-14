import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
FILES = sorted(
    [
        *ROOT.glob("skills/*/SKILL.md"),
        *ROOT.glob("plugins/*/skills/*/SKILL.md"),
        *ROOT.glob("agents/*.md"),
        *ROOT.glob("plugins/*/agents/*.md"),
    ]
)


@pytest.mark.parametrize("path", FILES, ids=lambda p: str(p.relative_to(ROOT)))
def test_frontmatter_is_strict_yaml(path: Path) -> None:
    """OpenCode skips skills whose frontmatter is not strict YAML (e.g. a bare colon)."""
    match = re.match(r"^---\n(.*?)\n---\n", path.read_text(), re.S)
    assert match, "missing frontmatter"
    data = yaml.safe_load(match.group(1))
    assert data["name"] and data["description"]


SKILL_FILES = [p for p in FILES if p.name == "SKILL.md"]


@pytest.mark.parametrize("path", SKILL_FILES, ids=lambda p: str(p.relative_to(ROOT)))
def test_skill_meets_opencode_rules(path: Path) -> None:
    """OpenCode needs name == dir name, a lowercase-hyphen name, and a 1-1024 char description."""
    match = re.match(r"^---\n(.*?)\n---\n", path.read_text(), re.S)
    assert match
    data = yaml.safe_load(match.group(1))
    assert data["name"] == path.parent.name
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", data["name"])
    assert 1 <= len(data["description"]) <= 1024


def test_skill_names_are_unique() -> None:
    """OpenCode drops later skills that share a name with an earlier one."""
    names = [p.parent.name for p in SKILL_FILES]
    assert len(names) == len(set(names))
