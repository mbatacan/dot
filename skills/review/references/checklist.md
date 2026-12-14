# Code Quality Review Checklist

### Security (must fix if violated)
- [ ] No hardcoded API keys, passwords, or tokens
- [ ] No secrets in comments or string literals
- [ ] Sensitive file paths not exposed in logs or error messages
- [ ] User-supplied input validated before use
- [ ] No SQL built by string concatenation (use parameterized queries)

### Correctness (must fix if a logic error, should fix if an edge case)
- [ ] No off-by-one errors in loops or slices
- [ ] None/null/undefined handled where a value can be missing
- [ ] No mutable default arguments (`def fn(x=[])`)
- [ ] Errors are handled or raised, not silently swallowed

### Code quality
- [ ] Functions have a single responsibility (use 30 lines as a rough guide, not a hard rule)
- [ ] No copy-pasted code blocks — suggest extraction to a shared function
- [ ] Magic numbers and strings are named constants
- [ ] Error handling present for all I/O operations (file, network, DB, subprocess)
- [ ] No commented-out code left in
- [ ] No dead code (unreachable branches, unused variables/imports)

### Documentation
- [ ] Public functions/methods have docstrings or JSDoc
- [ ] Complex logic has inline comments explaining *why*, not *what*
- [ ] README or CLAUDE.md is up to date if behavior changed

### Testing
- [ ] New functions have corresponding test coverage
- [ ] Changed behavior is reflected in updated tests
- [ ] Tests cover edge cases, not only happy path
- [ ] No `# TODO: add tests` or `// TODO: add tests` left behind
- [ ] Tests don't use production data or hardcoded credentials

## Python-specific checks
- [ ] Type hints on all function signatures
- [ ] No bare `except:` — always catch specific exception types
- [ ] `pandas` operations avoid chained assignment — use `.loc` or `.assign` instead
- [ ] Large DataFrames passed by reference, not unnecessarily copied
- [ ] New imports have corresponding entries in `pyproject.toml` dependencies
- [ ] No `sys.path` edits, `os.chdir`, or repo-relative imports to make something importable — make it a package, or set pytest `pythonpath`
- [ ] Functions that accept/return DataFrames document the expected columns/dtypes

## ML/DS/DE-specific checks
- [ ] Training, eval, or feature code: apply the leakage, reproducibility, and split sections of `skills/ml-review/references/checklist.md`
- [ ] No hard-coded absolute local paths (`/Users/`, `C:\Users\`, `/home/`) — use relative paths or `pathlib`
- [ ] Large artifacts (`.pkl`, `.h5`, `.ckpt`, `.pt`, `.parquet` >10 MB) not committed to git — use DVC, Git LFS, or object storage
- [ ] SQL: no `SELECT *` in production models; no string-concatenated SQL; large scans have a `WHERE` or partition filter
- [ ] Spark: no `collect()` / `toPandas()` on large data; tables referenced as `catalog.schema.table`
- [ ] Notebooks (`.ipynb`): sequential execution counts, no large outputs committed, no secrets in cells

## TypeScript-specific checks
- [ ] No `any` types unless absolutely necessary (require a comment explaining why)
- [ ] `async` functions always `await` or explicitly return the Promise — no floating promises
- [ ] API route handlers validate request body before accessing fields
- [ ] Environment variables accessed via a typed config module, not `process.env.X` directly
- [ ] React component props are typed (not `any` or untyped object)
- [ ] Supabase calls check the returned `error` before using `data`
