from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_every_rule_is_imported_or_limited_to_matching_files() -> None:
    """Claude Code loads every file in ~/.claude/rules unless it has a `paths:` block."""
    imports = (ROOT / "claude" / "CLAUDE.md").read_text()
    for rule in sorted((ROOT / "rules").glob("*.md")):
        imported = f"@~/.claude/rules/{rule.name}" in imports
        limited = rule.read_text().startswith("---\npaths:\n")
        assert imported != limited, f"{rule.name}: import it in claude/CLAUDE.md or add `paths:`"


def test_both_agent_files_list_the_same_rules() -> None:
    """Codex reads AGENTS.md and Claude Code reads CLAUDE.md; a rule must be in both."""
    claude, agents = (
        {line for line in (ROOT / name).read_text().splitlines() if line.startswith("| ")}
        for name in ("CLAUDE.md", "AGENTS.md")
    )
    assert claude == agents
