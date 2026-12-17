# CLAUDE.md

This file provides guidance to Claude Code when working with code in this repository. Global behavioral guidelines already live in `~/.claude/CLAUDE.md` and apply automatically — this file only covers what's specific to this repo.

## Repository purpose

This is a personal dotfiles repo. The main thing in it is the `ds-lifecycle` Claude Code plugin: skills, agents, and hooks covering the full data science lifecycle (data engineering, EDA, feature engineering, cleaning, model development/testing/evaluation, deployment, ML architecture, and DS-specific review). It is not an application — no build, no runtime — but skill `scripts/` and `scripts/` are real Python with a `tests/` suite that must pass.

The repo is also registered as a **local plugin marketplace**, so the plugin loads live — no copy/sync step, no drift between the repo and what Claude Code runs.

Other tool configs live alongside it in their own top-level folders (currently `vim/`) — unrelated to the plugin, just versioned here for the same reason. Don't fold them into the plugin's structure or conventions (they're not skills/agents/hooks) and don't apply the plugin's Python/tooling conventions to them.

## Working in this repo

- **DS stack assumption:** pandas, scikit-learn, XGBoost/LightGBM, PyTorch/Lightning, MLflow, Databricks (PySpark/Delta). Don't write generic examples. Defaults for every layer are in `rules/stack.md`.
- **Run skill scripts** with `uv run --project "${CLAUDE_PLUGIN_ROOT}" python "${CLAUDE_PLUGIN_ROOT}/skills/<name>/scripts/<x>.py" <args>` so they never depend on the target project's environment.
- **Skill scripts are self-contained.** Each script carries its own small `load_table()` (CSV, Parquet, JSON, Feather by extension) and imports only the stdlib and declared dependencies — no `sys.path` edits, `os.chdir`, or repo-relative imports. `tests/test_no_import_hacks.py` enforces this; tests reach scripts through `pythonpath` in `pyproject.toml` (add a new script's dir there and to `[tool.ty.environment].extra-paths`).
- **Keep SKILL.md thin.** Parse args, name the script, describe output — long checklists go in `references/`.
- **Adding things:** where a new skill, agent, rule, playbook, or plugin goes, and how to keep a work branch, is in `docs/extending.md`.
- **Tooling is ruff + ty**, not black/mypy — `ruff format`, `ruff check --fix`, `ty check`. Hooks and the `lint` skill fail loudly if `ty` isn't installed; no silent fallback to a different type checker.

- **One plugin.** `ds-lifecycle` is the repo root (`skills/`, `agents/`). Setting up another tool from this layout is described in `SETUP.md`.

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

## Design

This repo has a docs site and diagrams, so it opts in to the design rule:

@~/.claude/rules/design.md
