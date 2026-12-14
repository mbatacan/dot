---
name: lint
description: >-
  Format and type-check Python files with ruff + ty (fast Astral tooling — no black, no mypy).
  Usage: /lint [path-or-glob]
---

Lint and type-check: $ARGUMENTS

No argument: target the files written or modified in this session.

Examples:
- `/lint`
- `/lint src/churn/`
- `/lint 'tests/**/*.py'`

An argument is a file path or glob.

## Step 1: Format

Run `ruff format` on the target:

```bash
uv run ruff format <target>
```

If the project has no `uv` project (no `pyproject.toml`), fall back to a bare `ruff format <target>` — but if `ruff` isn't on PATH either, stop and tell the user to install it (`uv tool install ruff`). Do not skip formatting silently.

## Step 2: Lint with auto-fix

```bash
uv run ruff check --fix <target>
```

Report what was auto-fixed and what remains (ruff prints remaining violations after `--fix`). Don't silently drop remaining violations — list them.

## Step 3: Type-check with ty

```bash
uv run ty check <target>
```

If the project doesn't have `ty` as a dependency yet, run it via `uvx` instead so it doesn't require a prior `uv add --dev ty`:

```bash
uvx ty check <target>
```

**Do not fall back to mypy or pyright if this fails or errors out for a reason other than "not installed."** If `uv`/`uvx` itself is missing from PATH, stop and tell the user — don't silently skip type checking. `ty` is still evolving; a false positive is possible, but the fix is to report it, not to swap type checkers.

## Step 4: Report

Summarize:
- Files formatted (any changed by `ruff format`)
- Lint violations fixed vs. remaining (with rule codes)
- Type errors found (file:line, rule, message) — group by file

If everything is clean, say so plainly. If `ty` reported errors, list them; don't editorialize on whether they're "real" bugs unless asked — that's the user's call.
