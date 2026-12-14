# Python Standards

## Environment
- Use `uv` for dependency management and virtual environments.
- Lint and format with `ruff`, type-check with `ty`. Not black or mypy.
- No `from __future__ import ...` — ever.
- No `sys.path` edits or `os.chdir` to make imports work. Standalone scripts import only the stdlib and declared dependencies; for tests, set `pythonpath` in `pyproject.toml`.

## Typing
- Always include type hints on function arguments and return types.
- Use `->` return annotations on every function, including `-> None`.

## Docstrings
- Large/complex functions: full docstring with description, Args, and Returns sections.
- Helper/simple functions: one-line docstring describing what it does. No Args section needed.
- No docstring is better than a wrong or stale one.

## Structure
- Three layers, imports pointing down only: thin scripts, reusable functions and classes, Pydantic schemas. No fourth layer.
- Pydantic models validate config and data at the edge, once. Code inside trusts them.
- A script takes one config file path, validates it into the config model, and calls package code. Values live in the config file, not in code.
- For an ML project, the layout is `skills/ds-flow/references/project-layout.md`.

## OOP
- Use classes for reusable, stateful things. Don't force OOP on simple logic.
- Inheritance is fine but keep it shallow — one level deep is usually enough.
- Base classes are appropriate for agent/model hierarchies. Data processing classes rarely need inheritance.
- Prefer composition over deep inheritance chains.

## Testing
- Write simple `pytest` tests. No over-engineered fixtures unless necessary.
- Tests live in `tests/` mirroring the structure of the source.
- A test that clearly shows what broke is better than a clever one that doesn't.
