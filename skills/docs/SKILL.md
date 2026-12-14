---
name: docs
description: >-
  Keep documentation short, plain, and true to the code: size docstrings to the function, write module specs, and
  find docs that no longer match the code. Usage: /docs docstrings <path> | spec <module> | drift [paths]
---

Documentation task: $ARGUMENTS

No argument: run `drift` on the docs that mention files changed on this branch.

Examples:
- `/docs`
- `/docs drift README.md docs/`
- `/docs docstrings src/churn/features/build.py`
- `/docs spec src/churn/training`

The first token is the mode: `docstrings`, `spec`, or `drift`. Write in the plain words of `rules/concise.md`: a manager or stakeholder with general background should follow it. Documentation only; never change logic.

## docstrings `<path>`
Size to the function, per `rules/python.md`: helpers get one line or none; large or complex functions get description, Args, Returns. Shorten or delete a docstring that is wrong, stale, or restates the name. For DataFrame functions state the input columns and the grain (one row per what?); for pipelines, state what happens on nulls and bad rows. TypeScript: `references/jsdoc.md`.

## spec `<module>`
Write a module spec from `references/module-spec.md`: purpose, inputs and outputs with schema and grain, invariants, failure behaviour, owner. Read the module first; mark anything you inferred.

## drift `[paths]`
Read the docs (default: `docs/` and `README.md`) and check each concrete reference against the repo:
- a backticked path exists (`git ls-files | grep <name>`), and a `file:line` is not past the end of the file;
- a backticked `name()` or class is still defined (`grep -rn "def name"`);
- a mermaid node label that names a path or table still exists;
- a command or flag in a how-to still appears in the code or help output.

For each miss, decide: fix the doc, or the code moved and the doc is right (say so). Skip templated text and `/skill` commands. Report the list before editing.

For the architecture doc with diagrams, use `/map-out`.

## Report
Files written, what was shortened or removed, drift items left open and why.
