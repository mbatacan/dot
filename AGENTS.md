# AGENTS.md

This file provides guidance to Codex CLI and OpenCode (both read `AGENTS.md`) when working in this repository. Global behavioral guidelines already live in `~/.codex/AGENTS.md` / `~/.config/opencode/AGENTS.md` and apply automatically — this file only covers what's specific to this repo.

## Repository purpose

This is a personal dotfiles repo. The main thing in it is `skills/` — the same skill set used as the `ds-lifecycle` Claude Code plugin (see `CLAUDE.md`), covering the full data science lifecycle: data engineering, EDA, feature engineering, cleaning, model development/testing/evaluation, deployment, ML architecture, and DS-specific review. It is not an application — no build, no runtime — but skill `scripts/` and `scripts/` are real Python with a `tests/` suite that must pass.

Codex sees the same `skills/` directory Claude Code does, via a checked-in symlink at `.agents/skills -> ../skills` — not a copy. Editing a skill here is visible to both tools immediately.

Other tool configs live alongside it in their own top-level folders (currently `vim/`) — unrelated to the skills, just versioned here for the same reason.

## Layout

```
dot/
├── .claude-plugin/          # Claude Code plugin manifest (marketplace.json, plugin.json)
├── skills/<name>/
│   ├── SKILL.md              # thin dispatcher — args, output format, points to references/
│   ├── scripts/*.py           # computation only (stats, reports), testable in isolation
│   └── references/*.md        # long checklists loaded on demand, not inline in SKILL.md
├── agents/*.md               # subagent definitions (Claude format; exported to Codex TOML / OpenCode md)
├── hooks/                    # Claude Code PreToolUse/PostToolUse hooks (Claude-only)
├── tests/                    # pytest over skill scripts (mirrors skills/)
├── .agents/skills            # symlink -> ../skills (project-level discovery for Codex and OpenCode)
├── rules/, claude/           # Claude Code global config; core rules flattened into ~/.codex/AGENTS.md by install.sh; web.md/typescript.md are opt-in
├── scripts/export_harnesses.py  # generates Codex/OpenCode instructions and agents from the Claude sources
├── install.sh                # new-workstation bootstrap
└── vim/.vimrc                # unrelated dotfile — see "Other dotfiles" in README.md
```

## Working in this repo

- **DS stack assumption:** pandas, scikit-learn, XGBoost/LightGBM, PyTorch/Lightning, MLflow, Databricks (PySpark/Delta). Don't write generic examples. Defaults for every layer are in `rules/stack.md`.
- **`${CLAUDE_PLUGIN_ROOT}` is Claude-specific and unset under Codex.** SKILL.md files use it for `uv run --project "${CLAUDE_PLUGIN_ROOT}" python ".../scripts/x.py"`. Under Codex, substitute the repo root instead. The generated `~/.codex/AGENTS.md` states that absolute path, so this works from any project; inside this repo it is also just `.` — e.g. `uv run --project . python skills/<name>/scripts/<x>.py`.
- **Skill scripts are self-contained.** Each script carries its own small `load_table()` (CSV, Parquet, JSON, Feather by extension) and imports only the stdlib and declared dependencies — no `sys.path` edits, `os.chdir`, or repo-relative imports. `tests/test_no_import_hacks.py` enforces this; tests reach scripts through `pythonpath` in `pyproject.toml` (add a new script's dir there and to `[tool.ty.environment].extra-paths`).
- **Keep SKILL.md thin.** Parse args, name the script, describe output — long checklists go in `references/`. Describe argument parsing in prose (not just `$ARGUMENTS`, which is a Claude Code template substitution Codex doesn't perform) so instructions read correctly here too.
- **Adding things:** where a new skill, agent, rule, playbook, or plugin goes, and how to keep a work branch, is in `docs/extending.md`.
- **Tooling is ruff + ty**, not black/mypy — `ruff format`, `ruff check --fix`, `ty check`. No silent fallback to a different type checker if `ty` isn't installed.
- **Agents are authored once, in Claude format (`agents/*.md`).** `install.sh` generates Codex TOML (`~/.codex/agents/`) and OpenCode Markdown from them via `scripts/export_harnesses.py` — edit the source, not the generated copies. Hooks (`hooks/`) are Claude Code-only and are not exported.
- **Skills reach Codex through `~/.agents/skills/<name>` symlinks (global) and `.agents/skills` (this repo).** Don't also install the plugin through Codex's marketplace: that copies a stale snapshot into `~/.codex/plugins/cache/`.

## Rules and what enforces them

A rule that nothing enforces is a wish. When a mistake repeats, add an enforcer here rather than more prose.

| Rule | Enforced by |
|---|---|
| Skill scripts import only the stdlib and declared dependencies (no `sys.path`, `os.chdir`) | `tests/test_no_import_hacks.py` |
| Every agent report ends with Evidence and Not verified | `tests/test_agent_reports.py` |
| Key DS skills have a Definition of done of 5 to 10 checks | `tests/test_definition_of_done.py` |
| Every `SKILL.md` and agent has valid frontmatter | `tests/test_frontmatter.py` |
| Every skill works with no argument and shows examples | `tests/test_skill_examples.py` |
| Lifecycle skills end with a `Next step` pointing to `stages.md` | `tests/test_next_step.py` |
| Every skill and agent appears in `docs/skills-map.md` | `tests/test_skills_map.py` |
| Codex/OpenCode exports are generated from `agents/` and skills, never hand-edited | `tests/scripts/test_harness_exports.py`, `scripts/check_harnesses.py` |
| Install links into the repo, backs up what it replaces, and the test never touches the repo's `build/` | `tests/scripts/test_install.py` |
| A rule loads everywhere only if `claude/CLAUDE.md` imports it; any other has a `paths:` block | `tests/test_rules_loading.py` |
| Worktrees are made in `<repo>/.worktrees/` or `<repo>/.claude/worktrees/`, never beside the repo | `hooks/pre_tool_worktree_path.py`, `tests/test_worktree_path_hook.py` |
| No secrets in the repo | `gitleaks` in `scripts/git-hooks/pre-commit` |
| Formatting, lint, types, tests pass | `scripts/git-hooks/pre-commit` on every commit (no CI gate yet) |
| No raw hashes or run IDs in text people read | `/clean prose` (rule P23) |
| Skills stay thin, long checklists in `references/` | judgment, no enforcer |

## Development approach

This is a personal dev environment under active construction, not a production system:
- Don't over-engineer. Flat directories and small scripts are the right level of complexity.
- Iterate quickly — the cost of a wrong decision here is low.
- No abstraction for its own sake. If a new skill doesn't fit the existing pattern, question the pattern before adding indirection.
