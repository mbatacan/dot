import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOT_MODE = ROOT / "skills" / "dot-mode"


def test_every_playbook_and_principle_is_in_the_table() -> None:
    """A file nobody routes to is dead; a row with no file is a broken link."""
    text = (DOT_MODE / "SKILL.md").read_text()
    for kind, pattern in (("playbooks", r"`([a-z-]+\.md)`"), ("principles", r"- `([a-z-]+)`")):
        on_disk = {p.stem for p in (DOT_MODE / "references" / kind).glob("*.md")}
        named = {Path(n).stem for n in re.findall(pattern, text)}
        listed = named & on_disk if kind == "principles" else named
        assert on_disk <= named, f"add to dot-mode SKILL.md: {sorted(on_disk - named)}"
        if kind == "playbooks":
            assert listed <= on_disk, f"no file for: {sorted(listed - on_disk)}"
