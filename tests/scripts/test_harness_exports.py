import re
import subprocess
import sys
import tomllib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def test_exports_are_valid_for_codex_and_opencode(tmp_path: Path) -> None:
    """Generate both exports into temp dirs and check every output parses in its target format."""
    codex, opencode = tmp_path / "codex", tmp_path / "opencode"
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "export_harnesses.py"),
            "--dot-dir",
            str(ROOT),
            "--codex-home",
            str(codex),
            "--opencode-home",
            str(opencode),
        ],
        check=True,
        capture_output=True,
    )
    toml_files = sorted((codex / "agents").glob("*.toml"))
    md_files = sorted((opencode / "agents").glob("*.md"))
    assert toml_files and len(toml_files) == len(md_files)
    for path in toml_files:
        tomllib.loads(path.read_text())
    for path in md_files:
        match = re.match(r"^---\n(.*?)\n---\n", path.read_text(), re.S)
        assert match, path
        data = yaml.safe_load(match.group(1))
        assert data["mode"] == "subagent" and data["description"], path
    for home in (codex, opencode):
        text = (home / "AGENTS.md").read_text()
        assert str(ROOT) in text and "Documents/github" not in text
