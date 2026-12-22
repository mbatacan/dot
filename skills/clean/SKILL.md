---
name: clean
description: >-
  Find what should not be there and cut or fix it: stock phrases and filler in prose, dead code, bad code,
  comments and docstrings that can go, docs that no longer match the code, notebook mess, and a whole repo
  that is off the dot rules, and instructions written for older models. Proposes first, applies on approval
  with tests gating. Usage: /clean [prose | code | docs | notebook | repo | agents] [path | diff]
---

Clean: $ARGUMENTS

No argument: use the files changed on this branch against the default branch, and pick the modes from what they are (`.md` and docstrings: prose and docs; `.py`: code; `.ipynb`: notebook).

Examples:
- `/clean`
- `/clean prose docs/ml_spec.md`
- `/clean code src/churn/features/`
- `/clean docs`
- `/clean notebook notebooks/eda.ipynb`
- `/clean repo ~/git/old-project`
- `/clean agents CLAUDE.md`

The first token may be a mode; the rest is a file, a directory, or `diff`. `repo` and `agents` run only when named: `repo` changes a repo the user may not have touched in a while, and `agents` cuts instructions that may still matter.

Every mode reads first, proposes a list (`file:line`, rule or reference id, before, after, lines saved, risk), and changes nothing until the user approves. A cut that could change behaviour goes in as a question, not a cut. Write plainly, per `rules/concise.md`. Never touch quoted text, generated files, or lines outside the scope.

## prose
Text written for other people: `.md` files, docstrings and comments in `.py`, markdown cells in notebooks. Read it against `references/prose.md`, `references/ml.md` for modelling claims, and `references/comments.md` for code comments. A claim with no number gets a question ("what is the number?"), not an invented one. Re-read the result once for meaning the rewrite changed.

## code
Run the project's tests first; with no passing baseline, stop and say so. Then:
1. `uv run ruff check --select F401,F811,F841,ARG,ERA001 <paths>` for unused imports, redefinitions, unused variables and arguments, and commented-out code.
2. Dead code: `references/dead-code.md`.
3. Bad code: `references/bad-code.md`.
4. Cuts that need no judgment (comment restates the line, docstring longer than the code, wrapper that only renames): `references/cut.md`.

After applying, rerun tests, `ruff check`, `ruff format --check`, and `ty check`, and report net lines removed. Never edit a test to make it pass; a test of dead code goes with the code.

## docs
Docs that no longer match the code, and docstrings sized wrong. Follow `skills/docs/SKILL.md` for `drift` and `docstrings`. Report the list before editing.

## notebook
Read the notebook against `references/notebook.md`. Audit only: modify the notebook with `NotebookEdit` after the user confirms, and never strip outputs or remove cells without it.

## agents
Instructions written for older models: `CLAUDE.md`, `rules/`, and skills. A newer model may already do what a line asks. For each line, ask in order:
1. Does the repo already show it? Cut.
2. Could a check catch it (a test, a lint rule, a hook)? Make the check, then cut the line.
3. Is it judgment? Keep it only if it changes behaviour.

Before cutting a judgment line, run one real task with and without it and compare. One task is weak evidence, so report what differed and what was not tested.

## repo
Audit the whole repo against `references/repo-checklist.md`, then look past it: a leaky split, an ML notebook with the conclusion buried, SQL built from strings (`/ml-review` or `/sql-review` for those). Rank the findings per group with the rule behind each (`rules/*.md`), effort S/M/L, and the fix (`references/repo-fixes.md`). Ask which groups to apply. Work one group per branch and per commit, never on the default branch, and run the tests, `ruff`, and `ty` after each group. Finish with a table of what changed and what was left, and `/pr-description` for each branch.

Never delete data, model files, or history. A tracked data file or secret is reported with the steps (untrack, ignore, rotate) and waits for the user.
