import json
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_version_strings_match() -> None:
    """The project and the plugin manifest must carry the same version."""
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    assert json.loads((ROOT / ".claude-plugin/plugin.json").read_text())["version"] == project


def test_changelog_has_current_version() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    assert f"## {project}" in (ROOT / "CHANGELOG.md").read_text()
