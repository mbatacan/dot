# Set up these skills

Paste the prompt below into the coding agent you want to use (Claude Code, Codex, Kiro, OpenCode, or another), with a clone of this repo where it can read it.

```text
Set up the skills from my dot repo in this tool. The repo is at: <path to the clone>

1. Read AGENTS.md, then install.sh and scripts/export_harnesses.py to see what is already automated.
2. Work out how this tool loads skills, agents, instructions, and hooks. Check its current docs; do not assume it works like Claude Code.
3. Map the layout:
   - skills/<name>/  one skill: SKILL.md, with optional references/ and scripts/
   - agents/*.md     one subagent each
   - claude/CLAUDE.md and rules/*.md  standing instructions
   - hooks/          checks that run around tool calls
4. Prefer links into the clone over copies, so a pull updates everything. Where the tool needs another format, generate it from these files; never hand-edit a generated copy.
5. If install.sh already covers this tool, use it. If not, say what it cannot carry over (slash commands, user-only skills, hooks, per-agent tool limits).
6. Show me the plan and every file outside the clone that you would create or replace, and wait for my yes. Back up anything you replace. Ask before installing any tool.
7. After setup, prove it: list the skills this tool can see, run /dot-mode on a small read-only question, and tell me which playbook it opened.
```
