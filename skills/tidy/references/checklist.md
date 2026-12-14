# Audit checklist

Read the repo and note each item that is off. Use `git ls-files` for what is tracked.

**Tooling**
- Dependencies managed by uv (`uv.lock`), not Poetry, `requirements.txt`, or `setup.py`.
- `[tool.ruff]` and `[tool.ty]` in `pyproject.toml`; no black, mypy, flake8, or isort config left.
- A `tests/` directory with pytest tests.
- `.pre-commit-config.yaml`, including a secrets scan.

**Layout** (DS repos only)
- One package per stage, scripts in `scripts/`, config values in `configs/`, as in `skills/ds-flow/references/project-layout.md`. List by name the packages missing for stages the project uses.

**Hygiene**
- `.gitignore` exists and covers data, model files, `.env`, `.venv`, notebook checkpoints.
- No tracked data or model files (`*.csv`, `*.parquet`, `*.pkl`, `*.joblib`, `*.pt`, `*.ckpt`) and no tracked secrets (`.env`, `credentials.json`, keys).
- Tracked notebooks have small or no outputs (`/notebook-clean`).

**Docs**
- A README that says what the repo does and how to run it.
- A `CHANGELOG.md` (`rules/git.md`).

**CI**
- A config for the repo's host: `.github/workflows/` or `.gitlab-ci.yml`.

**Code** (sample a few modules; do not count every function)
- No `from __future__ import ...`, `sys.path` edits, or `os.chdir` (`rules/python.md`).
- Functions have type hints and `->` return annotations.
- No `except:` or `except Exception: return default` (`~/.claude/CLAUDE.md` section 5).
- ML code: split before fit, seeds set, no test-set tuning (`/ml-review`). SQL: grain stated, no f-string SQL (`/sql-review`).
