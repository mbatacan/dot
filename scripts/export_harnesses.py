#!/usr/bin/env python3
"""Export this repo's Claude Code config to other agent harnesses (Codex, OpenCode).

Neither harness supports `@import` in its global instructions file, and their agent
formats differ from Claude Code's, so this generates:
  - a flattened AGENTS.md (claude/CLAUDE.md with rules/*.md inlined) for each harness
  - agents/<name>.toml for Codex and agents/<name>.md for OpenCode, from agents/*.md

Outputs are generated files (the repo stays the single source). install.sh points the
--codex-home / --opencode-home dirs at the repo's build/ and symlinks them into place.
An existing differing file is moved to <file>.bak.<stamp> before being replaced.
"""

import argparse
import json
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

WRITE_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}


@dataclass
class Agent:
    """A Claude Code agent definition split into frontmatter fields and body."""

    name: str
    description: str
    tools: list[str]
    body: str


def parse_agent(text: str) -> Agent:
    """Parse a Claude Code agent .md file (simple `key: value` frontmatter)."""
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise ValueError("Agent file has no frontmatter")
    fields = {}
    for line in parts[1].strip().splitlines():
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    for required in ("name", "description"):
        if not fields.get(required):
            raise ValueError(f"Agent frontmatter is missing '{required}'")
    tools = [t.strip() for t in fields.get("tools", "").split(",") if t.strip()]
    return Agent(fields["name"], fields["description"], tools, parts[2].strip())


def _preamble(dot_dir: str) -> str:
    """Tell a non-Claude harness what Claude-specific names in the agent body mean."""
    return (
        f"Plugin root: `{dot_dir}`. Wherever these instructions say `${{CLAUDE_PLUGIN_ROOT}}` "
        'or "the plugin root", use this path. Tool names such as Glob, Grep, and Read are '
        "Claude Code's; use your harness's equivalent file search, grep, and read tools."
    )


def _toml_multiline(text: str) -> str:
    """Render text as a TOML basic multi-line string."""
    escaped = text.replace("\\", "\\\\").replace('"""', '\\"\\"\\"')
    return f'"""\n{escaped}\n"""'


def to_codex_toml(agent: Agent, dot_dir: str, model: str = "", reasoning_effort: str = "") -> str:
    """Render a Codex custom-agent TOML.

    Agents without write tools get `sandbox_mode = "read-only"`. Model and reasoning effort
    are written only when given (work profile); otherwise they inherit the parent's.
    """
    instructions = f"{_preamble(dot_dir)}\n\n{agent.body}"
    lines = [
        f"name = {json.dumps(agent.name)}",
        f"description = {json.dumps(agent.description, ensure_ascii=False)}",
    ]
    if model:
        lines.append(f"model = {json.dumps(model)}")
    if reasoning_effort:
        lines.append(f"model_reasoning_effort = {json.dumps(reasoning_effort)}")
    if not WRITE_TOOLS & set(agent.tools):
        lines.append('sandbox_mode = "read-only"')
    lines.append(f"developer_instructions = {_toml_multiline(instructions)}")
    return "\n".join(lines) + "\n"


def to_opencode_md(agent: Agent, dot_dir: str) -> str:
    """Render an OpenCode subagent .md; agents without write tools get `edit: deny`."""
    lines = [
        "---",
        f"description: {json.dumps(agent.description, ensure_ascii=False)}",
        "mode: subagent",
    ]
    if not WRITE_TOOLS & set(agent.tools):
        lines += ["permission:", "  edit: deny"]
    lines += ["---", "", _preamble(dot_dir), "", agent.body, ""]
    return "\n".join(lines)


def flatten_instructions(claude_md: str, rules_dir: Path, dot_dir: str, profile: str = "") -> str:
    """Inline the rules CLAUDE.md imports or lists, and append where the skills live.

    Codex and OpenCode cannot load a rule by file type, so the listed ones go in whole.

    profile "work" also appends claude/work.md; any other non-empty profile raises.
    """
    if profile not in ("", "work"):
        raise ValueError(f"Unknown profile '{profile}': expected 'work' or empty")
    out = []
    for line in claude_md.splitlines():
        match = re.fullmatch(r"@(\S+)|- `~/\.claude/rules/(\S+)`", line.strip())
        if match:
            rule = (rules_dir / Path(match.group(1) or match.group(2)).name).read_text()
            out.append(re.sub(r"\A---\n.*?\n---\n+", "", rule, flags=re.DOTALL).rstrip())
        else:
            out.append(line)
    text = "\n".join(out).replace("# CLAUDE.md", "# AGENTS.md", 1)
    skills = (
        "\n\n## ds-lifecycle skills\n"
        f"Data science / ML lifecycle skills live in `{dot_dir}/skills`. Where a SKILL.md "
        f"mentions `${{CLAUDE_PLUGIN_ROOT}}`, use `{dot_dir}`. `$ARGUMENTS` means whatever "
        "the user typed after the skill name. Run skill scripts with "
        f"`uv run --project {dot_dir} python <script>`.\n"
    )
    header = (
        "<!-- Generated by dot/install.sh from claude/CLAUDE.md + rules/*.md. "
        "Edit those, not this file. -->\n"
    )
    work = (
        f"\n\n{(Path(dot_dir) / 'claude/work.md').read_text().rstrip()}"
        if profile == "work"
        else ""
    )
    return header + text.rstrip() + skills + work


def find_agent_files(dot: Path, plugins: list[str] | None = None) -> list[Path]:
    """List agent files from the root plugin plus any named plugins; duplicate names raise.

    Plugins under plugins/ are opt-in: they are skipped unless named, so work-irrelevant
    agents from them are not exported into a shared Codex/OpenCode home.
    """
    files = sorted((dot / "agents").glob("*.md"))
    for name in plugins or []:
        plugin_dir = dot / "plugins" / name
        if not plugin_dir.is_dir():
            raise ValueError(f"Unknown plugin '{name}': no directory {plugin_dir}")
        files += sorted((plugin_dir / "agents").glob("*.md"))
    seen: dict[str, Path] = {}
    for path in files:
        name = parse_agent(path.read_text()).name
        if name in seen:
            raise ValueError(f"Duplicate agent name '{name}': {seen[name]} and {path}")
        seen[name] = path
    return files


def write_generated(path: Path, content: str, stamp: str) -> str:
    """Write content to path, backing up a differing existing file; return a status line."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_text() == content:
            return f"ok       {path} (up to date)"
        backup = path.with_name(f"{path.name}.bak.{stamp}")
        path.rename(backup)
        path.write_text(content)
        return f"backup   {path} -> {backup.name}; wrote new"
    path.write_text(content)
    return f"wrote    {path}"


def main() -> None:
    """CLI entry point: generate for whichever of --codex-home / --opencode-home is given."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dot-dir", required=True, type=Path)
    parser.add_argument("--codex-home", type=Path)
    parser.add_argument("--opencode-home", type=Path)
    parser.add_argument("--stamp", default=datetime.now().strftime("%Y%m%d%H%M%S"))
    parser.add_argument(
        "--plugin",
        action="append",
        default=[],
        help="also export agents from plugins/<name> (repeatable; default: core only)",
    )
    parser.add_argument("--profile", default="", help="'work' adds claude/work.md (default: none)")
    parser.add_argument("--model", default="", help="work profile only: Codex agent model")
    parser.add_argument(
        "--reasoning-effort", default="", help="work profile only: Codex agent reasoning effort"
    )
    args = parser.parse_args()
    if (args.model or args.reasoning_effort) and args.profile != "work":
        parser.error("--model and --reasoning-effort require --profile work")

    dot = args.dot_dir.resolve()
    instructions = flatten_instructions(
        (dot / "claude" / "CLAUDE.md").read_text(), dot / "rules", str(dot), args.profile
    )
    agents = [parse_agent(p.read_text()) for p in find_agent_files(dot, args.plugin)]

    if args.codex_home:
        print(write_generated(args.codex_home / "AGENTS.md", instructions, args.stamp))
        for agent in agents:
            path = args.codex_home / "agents" / f"{agent.name}.toml"
            print(
                write_generated(
                    path,
                    to_codex_toml(agent, str(dot), args.model, args.reasoning_effort),
                    args.stamp,
                )
            )
    if args.opencode_home:
        print(write_generated(args.opencode_home / "AGENTS.md", instructions, args.stamp))
        for agent in agents:
            path = args.opencode_home / "agents" / f"{agent.name}.md"
            print(write_generated(path, to_opencode_md(agent, str(dot)), args.stamp))


if __name__ == "__main__":
    main()
