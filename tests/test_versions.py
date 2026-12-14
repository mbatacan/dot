import json
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_version_strings_match() -> None:
    """The project and both plugin manifests must carry the same version."""
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    plugins = [
        json.loads((ROOT / p).read_text())["version"]
        for p in (".claude-plugin/plugin.json", "plugins/app-dev/.claude-plugin/plugin.json")
    ]
    assert plugins == [project, project]


def test_changelog_has_current_version() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    assert f"## {project}" in (ROOT / "CHANGELOG.md").read_text()
