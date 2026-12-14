---
name: uv-setup
description: >-
  Initialize a new project on uv, or migrate an existing Poetry/pip project to it, and wire up
  ruff + ty + pytest as dev dependencies. Usage: /uv-setup [path]
---

Set up or migrate to uv at: $ARGUMENTS

No argument: use the current directory.

Examples:
- `/uv-setup`
- `/uv-setup ~/git/old-project`

## Step 1: Detect current state

- No `pyproject.toml` → new project, run `uv init --lib` (or `uv init` for a script-style project — ask if ambiguous) in the target directory.
- `pyproject.toml` with `[tool.poetry]` → Poetry migration.
- `requirements.txt` / `requirements-dev.txt`, no `pyproject.toml` → pip migration.
- `pyproject.toml` already using `[project]` + `uv.lock` present → already on uv, skip to Step 3.

## Step 2: Migrate

**From Poetry:**
1. Read `[tool.poetry.dependencies]` and `[tool.poetry.group.dev.dependencies]`.
2. Rewrite `pyproject.toml` to the PEP 621 `[project]` table (`dependencies = [...]`), moving dev-only packages to `[dependency-groups] dev = [...]`.
3. Keep `[tool.poetry]` metadata (name, version, description) mapped to `[project]` equivalents.
4. Delete `poetry.lock`; run `uv lock` to generate `uv.lock`.
5. Do not delete `[tool.poetry]`-specific config that has no PEP 621 equivalent without flagging it to the user first.

**From pip / requirements.txt:**
1. Run `uv init` if there's no `pyproject.toml` yet.
2. `uv add $(cat requirements.txt)` and `uv add --dev $(cat requirements-dev.txt)` (strip version pins that conflict; let uv resolve).
3. Leave `requirements.txt` in place unless the user asks to remove it — some CI may still reference it.

## Step 3: Add fast tooling

```bash
uv add --dev ruff ty pytest
```

Then write (or merge into existing) this block in `pyproject.toml`:

```toml
[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B"]

[tool.ty]
# ty reads project settings from here; see https://github.com/astral-sh/ty for current keys.
```

Adjust `target-version` to match the project's actual minimum Python (check `requires-python` in `[project]`) rather than assuming 3.11 — don't silently override an existing `[tool.ruff]` block, merge into it.

## Step 4: Verify

```bash
uv sync
uv run ruff check .
uv run ty check .
uv run pytest --collect-only -q
```

Report what changed (packages migrated, files rewritten) and the result of each verify command. If `uv sync` fails, stop and show the error — don't try to work around a dependency resolution failure by pinning things arbitrarily.
