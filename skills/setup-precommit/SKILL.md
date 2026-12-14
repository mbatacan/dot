---
name: setup-precommit
description: Set up or upgrade pre-commit hooks for the current project
---

Set up or upgrade pre-commit hooks for the current project.

Examples:
- `/setup-precommit`

## Step 1: Detect project type

Check the current working directory for:
- `pyproject.toml` → Python project
- `package.json` + `tsconfig.json` → TypeScript/Node project
- Both → full-stack (handle both)

## Step 2: Check existing configuration

If `.pre-commit-config.yaml` already exists:
- Read the current config
- Report which hooks are already configured
- Only ADD missing hooks — do not remove or overwrite existing valid hooks
- If it has `repo:` entries that point at a URL, say so and offer to replace each with the local hook below. Do not replace them unasked.

## Step 3: Write `.pre-commit-config.yaml`

Every hook is `repo: local` with `language: system`, so pre-commit clones nothing and there are no `rev:` pins to update. The tools come from the machine: `uv` (which fetches Python tools from the package index the machine already uses) and a `gitleaks` binary.

### For Python projects:

```yaml
# Local hooks only: nothing is cloned from a hook repo.
# Needs on the machine: uv, gitleaks.

repos:
  - repo: local
    hooks:
      # File hygiene, from the pre-commit-hooks package
      - id: check-yaml
        name: check yaml
        language: system
        entry: uvx --from pre-commit-hooks check-yaml
        types: [yaml]
      - id: check-toml
        name: check toml
        language: system
        entry: uvx --from pre-commit-hooks check-toml
        types: [toml]
      - id: check-json
        name: check json
        language: system
        entry: uvx --from pre-commit-hooks check-json
        types: [json]
      - id: end-of-file-fixer
        name: fix end of files
        language: system
        entry: uvx --from pre-commit-hooks end-of-file-fixer
        types: [text]
      - id: trailing-whitespace
        name: trim trailing whitespace
        language: system
        entry: uvx --from pre-commit-hooks trailing-whitespace-fixer
        types: [text]
      - id: check-merge-conflict
        name: check for merge conflicts
        language: system
        entry: uvx --from pre-commit-hooks check-merge-conflict
        types: [text]
      - id: check-added-large-files
        name: check for large files
        language: system
        entry: uvx --from pre-commit-hooks check-added-large-files --maxkb=1000
      - id: no-commit-to-branch
        name: no commit to main
        language: system
        entry: uvx --from pre-commit-hooks no-commit-to-branch --branch main --branch master
        pass_filenames: false
        always_run: true

      # Secret scanning (see "Secret scanning" below)
      - id: gitleaks
        name: gitleaks
        language: system
        entry: gitleaks protect --staged --redact --no-banner
        pass_filenames: false

      # Lint, format, types: ruff + ty, not black or mypy
      - id: ruff
        name: ruff check
        language: system
        entry: uv run ruff check --fix --exit-non-zero-on-fix
        types: [python]
      - id: ruff-format
        name: ruff format
        language: system
        entry: uv run ruff format
        types: [python]
      - id: ty
        name: ty check
        language: system
        entry: uv run ty check
        types: [python]
        pass_filenames: false
```

`uv run` uses the project's own `ruff` and `ty`, so add them first if they are missing: `uv add --dev ruff ty`. In a repo with no `pyproject.toml` dev group, use `uvx ruff ...` and `uvx ty check` instead. To run tests on every commit, add a `pytest` hook the same way (`entry: uv run pytest -q`, `pass_filenames: false`, `always_run: true`); leave it out when the suite is slow.

### For TypeScript/Node projects:

Use the hygiene and `gitleaks` hooks above, then the project's own Node tools (`npm install` first; they must be in `devDependencies`):

```yaml
      - id: prettier
        name: prettier
        language: system
        entry: npx prettier --write
        types_or: [ts, tsx, javascript, jsx, json, css, markdown]
      - id: eslint
        name: eslint
        language: system
        entry: npx eslint --fix
        types_or: [ts, tsx, javascript, jsx]
      - id: tsc
        name: TypeScript type check
        language: system
        entry: npx tsc --noEmit
        pass_filenames: false
        always_run: true
```

### Secret scanning

Always include the `gitleaks` hook. GitHub secret scanning and push protection are free on public repos but unavailable on private repos of a personal account, so this hook is the only guard there. It scans staged changes at commit time. For a false positive (e.g. a fake key in a test fixture), add an allowlist entry in a `.gitleaks.toml` rather than removing the hook.

`gitleaks` is a Go binary, not a Python package, so `uvx` cannot supply it. Check with `gitleaks version`. If it is missing, tell the user how to get it and stop; do not drop the hook:
- macOS: `brew install gitleaks`
- Linux: the distro package if it has one (`sudo apt install gitleaks` on recent Debian and Ubuntu), or the release binary placed on `PATH`
- Locked-down machines: an internal package mirror, if there is one

## Step 4: Install pre-commit

Install the `pre-commit` tool from the package index, not from a hook repo:
```bash
uv tool install pre-commit   # once per machine
pre-commit install
```

If `uv` is not installed, tell the user to install it and re-run this command. `uvx pre-commit install` is not enough: the git hook it writes points into uv's cache, which can be cleared.

## Step 5: Update pyproject.toml (Python only)

Ensure ruff configuration is present (merge into an existing `[tool.ruff]` block rather than overwriting it):
```toml
[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W", "UP", "B"]
```

Adjust `target-version` to the project's actual `requires-python` minimum rather than assuming 3.11.

## Step 6: Optionally run against all files

Ask: "Run pre-commit against all existing files now? This may reformat many files at once."

If the user confirms, run:
```bash
pre-commit run --all-files
```

Report any failures and suggest fixes.

## Step 7: Report

Summarize:
- What hooks were added or updated
- What was already in place (if anything)
- Result of `pre-commit install`
- Any remaining failures from the all-files run
