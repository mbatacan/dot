# Fix map

| Finding | Fix | Notes |
|---|---|---|
| No uv, no ruff or ty config, old linter config | `/uv-setup`, then `/lint` | Migrating from Poetry or pip: check the lock resolves before removing the old file |
| No pre-commit | `/setup-precommit` | Includes the secrets scan |
| No tests | `/test` for the riskiest module first | Do not chase coverage; write tests that show what broke |
| Code for a stage sits outside its package; script or `configs/` missing | Move it into the layout in `project-layout.md` | One package per commit. A stage the project does not use needs no package |
| Tracked data, model, or secret | Report only | `git rm --cached`, add to `.gitignore`, rotate any secret. Removing it from history needs explicit approval (`rules/git.md`) |
| Notebook outputs | `/clean notebook` | Clears outputs only on confirmation |
| No `.gitignore` | Write one from the project type | Data, models, `.env`, `.venv`, notebook checkpoints |
| No README or changelog | `/map-out`, `/release` | Outcome first, per `rules/concise.md` |
| No CI | `ci-setup` agent | Pick the host from `git remote get-url origin` |
| `__future__` import, import-path edits | Remove, set `pythonpath` in `pyproject.toml` | `rules/python.md` |
| Missing type hints | Add per module with `ty check` as the gate | Large count: one module per commit |
| Verbose code or prose | `/clean code`, `/clean prose` | Run last, on the files the earlier groups touched |

Order: tooling, hygiene, tests, code, docs, CI. A formatter run before the logic changes keeps the diffs readable.
