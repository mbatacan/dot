## Codex CLI compatibility

Codex and OpenCode read these same skills: `.agents/skills` links here inside this repo, and `install.sh` links each skill into `~/.agents/skills/` for other projects. There is no copy to keep in sync.

See `AGENTS.md` for Codex-specific notes (it's the Codex analog of this file — keep both updated together when something in "Working in this repo" changes).

When writing a new SKILL.md, describe argument parsing in prose (e.g. "the first token is the file path") rather than relying only on Claude's literal `$ARGUMENTS` substitution, so the same instructions read correctly in Codex too. Also avoid hard-relying on `${CLAUDE_PLUGIN_ROOT}` without a fallback description, since that env var is unset under Codex — see `AGENTS.md`.
