---
name: trim
description: >-
  Find code, comments, and docstrings that can be cut without changing behaviour, propose the cuts
  with lines saved, and apply them on approval with tests gating. Use when a diff feels heavy or
  before a PR. Usage: /trim [path | diff]
---

Find what can be cut from: $ARGUMENTS

No argument: use the files changed on this branch against the default branch.

Examples:
- `/trim`
- `/trim src/churn/features/`
- `/trim diff`

The first token is a file or directory.

1. Run the project's tests. If they are not green, stop and say so; a trim needs a passing baseline.
2. Run `uv run ruff check --select F401,F841,ERA001 <paths>` for unused imports and variables and commented-out code.
3. Read the code and look for:
   - a docstring longer than the code it describes;
   - a comment that restates the next line;
   - a private function with one caller (inline it);
   - a `try/except` that returns a default (let it raise);
   - a wrapper that only renames, or a branch for a state that cannot happen;
   - a name of more than four words, a `Manager`/`Handler`/`Helper` suffix, or a term a stakeholder with general background could not read: say what it does in the plain word.
4. Propose the cuts as a list: `file:line`, what goes, lines saved, risk. A cut that could change behaviour goes in as a question, not a cut.
5. Apply only what the user approves. Re-run the tests, ruff, and ty; report the net lines removed.

Standards are in `rules/concise.md` and `rules/python.md`. Never trim a test to make it pass.
