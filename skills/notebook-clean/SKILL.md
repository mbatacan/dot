---
name: notebook-clean
description: >-
  Audit a Jupyter notebook for hygiene issues — out-of-order execution, large outputs, hard-coded
  paths, secrets in cells. Reports issues; only cleans with explicit confirmation. Usage:
  /notebook-clean <path.ipynb>
---

Audit notebook for hygiene issues: $ARGUMENTS

No argument: audit the notebooks changed on this branch. If none changed, ask which notebook.

Examples:
- `/notebook-clean`
- `/notebook-clean notebooks/eda.ipynb`

Read the notebook (`.ipynb` is JSON; `jq '.cells[] | {cell_type, execution_count}' <path>` is a quick view of order) and check:

- **Execution order:** `execution_count` rises top to bottom with no gaps or resets; a cell that was run out of order means the saved state is not a result (`rules/notebooks.md`).
- **Outputs:** large dataframes, images, or long logs. Embedded images (`image/png`) are the usual weight.
- **Paths:** hard-coded absolute local paths; config should come from the environment.
- **Secrets:** tokens, keys, or passwords in cells, apart from values read via `os.environ`.
- **Stale markdown:** markdown that refers to a name or result no longer in the code cell after it.
- **Shape:** the conclusion is in the first cell, and the notebook asks one question.

Present the report grouped by those headings. This is audit-only: after reporting, ask the user if they want specific issues fixed. Only modify the notebook with `NotebookEdit` if the user confirms — never strip outputs or remove cells without confirmation.
