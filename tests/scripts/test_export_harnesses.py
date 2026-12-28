import json
import tomllib

import pytest
from export_harnesses import (
    find_agent_files,
    flatten_instructions,
    parse_agent,
    to_codex_toml,
    to_opencode_md,
    write_generated,
)

READ_ONLY_AGENT = """---
name: demo-reviewer
description: Read-only reviewer: finds "bad" things (fast).
tools: Bash, Read, Grep, Glob
model: sonnet
---

You are a reviewer. Use \\n literally and a path like C:\\tmp.
"""

EDITOR_AGENT = READ_ONLY_AGENT.replace("Bash, Read, Grep, Glob", "Bash, Read, Write, Edit")


def test_parse_agent_splits_frontmatter_and_body():
    agent = parse_agent(READ_ONLY_AGENT)
    assert agent.name == "demo-reviewer"
    assert agent.description == 'Read-only reviewer: finds "bad" things (fast).'
    assert agent.tools == ["Bash", "Read", "Grep", "Glob"]
    assert agent.body.startswith("You are a reviewer.")


def test_parse_agent_missing_name_raises():
    with pytest.raises(ValueError, match="name"):
        parse_agent("---\ndescription: x\n---\nbody")


def test_codex_toml_round_trips_and_inherits_model():
    toml = to_codex_toml(parse_agent(READ_ONLY_AGENT), "/repo/dot")
    data = tomllib.loads(toml)
    assert data["name"] == "demo-reviewer"
    assert data["description"] == 'Read-only reviewer: finds "bad" things (fast).'
    assert "/repo/dot" in data["developer_instructions"]
    assert "Use \\n literally and a path like C:\\tmp." in data["developer_instructions"]
    assert "model" not in data and "model_reasoning_effort" not in data
    assert data["sandbox_mode"] == "read-only"


def test_codex_toml_editor_has_no_sandbox_line():
    data = tomllib.loads(to_codex_toml(parse_agent(EDITOR_AGENT), "/repo/dot"))
    assert "sandbox_mode" not in data


def test_codex_toml_model_and_effort_only_when_given():
    toml = to_codex_toml(parse_agent(READ_ONLY_AGENT), "/repo/dot", "gpt-x", "high")
    data = tomllib.loads(toml)
    assert data["model"] == "gpt-x" and data["model_reasoning_effort"] == "high"


def test_opencode_md_read_only_denies_edit():
    md = to_opencode_md(parse_agent(READ_ONLY_AGENT), "/repo/dot")
    assert "mode: subagent" in md
    assert f"description: {json.dumps(parse_agent(READ_ONLY_AGENT).description)}" in md
    assert "permission:\n  edit: deny" in md
    assert "model:" not in md and "tools:" not in md
    assert "/repo/dot" in md


def test_opencode_md_editor_has_no_permission_block():
    md = to_opencode_md(parse_agent(EDITOR_AGENT), "/repo/dot")
    assert "permission:" not in md


def test_flatten_inlines_rules_and_drops_import_lines(tmp_path):
    rules = tmp_path / "rules"
    rules.mkdir()
    (rules / "python.md").write_text("# Python Standards\n- use uv\n")
    claude_md = "# CLAUDE.md\nintro\n\n@~/.claude/rules/python.md\n\nend\n"
    out = flatten_instructions(claude_md, rules, "/repo/dot")
    assert "- use uv" in out
    assert "@~/.claude/rules" not in out
    assert "/repo/dot/skills" in out
    assert "${CLAUDE_PLUGIN_ROOT}" in out


def test_flatten_inlines_listed_rules_without_their_paths_block(tmp_path):
    (tmp_path / "sql.md").write_text('---\npaths:\n  - "**/*.sql"\n---\n\n# SQL Standards\n')
    out = flatten_instructions("# CLAUDE.md\n\n- `~/.claude/rules/sql.md`\n", tmp_path, "/repo/dot")
    assert "# SQL Standards" in out
    assert "paths:" not in out


def test_flatten_work_profile_appends_work_rules_only_when_asked(tmp_path):
    (tmp_path / "claude").mkdir()
    (tmp_path / "claude/work.md").write_text("# Work Profile\n- fan out\n")
    personal, work = (
        flatten_instructions("# CLAUDE.md\n", tmp_path / "rules", str(tmp_path), profile)
        for profile in ("", "work")
    )
    assert "Work Profile" not in personal
    assert "# Work Profile" in work


def test_flatten_unknown_profile_raises(tmp_path):
    with pytest.raises(ValueError, match="Unknown profile"):
        flatten_instructions("# CLAUDE.md\n", tmp_path, "/repo/dot", "home")


def test_flatten_missing_rule_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        flatten_instructions("@~/.claude/rules/nope.md\n", tmp_path, "/repo/dot")


def test_write_generated_new_unchanged_and_changed(tmp_path):
    target = tmp_path / "out" / "AGENTS.md"
    assert write_generated(target, "v1", "STAMP").startswith("wrote")
    assert write_generated(target, "v1", "STAMP").startswith("ok")
    status = write_generated(target, "v2", "STAMP")
    assert status.startswith("backup")
    assert target.read_text() == "v2"
    assert (tmp_path / "out" / "AGENTS.md.bak.STAMP").read_text() == "v1"


def _repo_with_web_plugin(tmp_path):
    (tmp_path / "agents").mkdir()
    (tmp_path / "agents" / "a.md").write_text(READ_ONLY_AGENT)
    plugin_agents = tmp_path / "plugins" / "web" / "agents"
    plugin_agents.mkdir(parents=True)
    (plugin_agents / "b.md").write_text(READ_ONLY_AGENT.replace("demo-reviewer", "web-demo"))


def test_find_agent_files_defaults_to_core_only(tmp_path):
    _repo_with_web_plugin(tmp_path)
    found = [p.relative_to(tmp_path).as_posix() for p in find_agent_files(tmp_path)]
    assert found == ["agents/a.md"]


def test_find_agent_files_includes_named_plugin(tmp_path):
    _repo_with_web_plugin(tmp_path)
    found = [p.relative_to(tmp_path).as_posix() for p in find_agent_files(tmp_path, ["web"])]
    assert found == ["agents/a.md", "plugins/web/agents/b.md"]


def test_find_agent_files_unknown_plugin_raises(tmp_path):
    _repo_with_web_plugin(tmp_path)
    with pytest.raises(ValueError, match="Unknown plugin 'nope'"):
        find_agent_files(tmp_path, ["nope"])


def test_find_agent_files_duplicate_name_raises(tmp_path):
    (tmp_path / "agents").mkdir()
    (tmp_path / "agents" / "a.md").write_text(READ_ONLY_AGENT)
    plugin_agents = tmp_path / "plugins" / "web" / "agents"
    plugin_agents.mkdir(parents=True)
    (plugin_agents / "b.md").write_text(READ_ONLY_AGENT)  # same agent name
    with pytest.raises(ValueError, match="demo-reviewer"):
        find_agent_files(tmp_path, ["web"])
