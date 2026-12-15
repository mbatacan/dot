# Notebook hygiene

Read the notebook (`.ipynb` is JSON; `jq '.cells[] | {cell_type, execution_count}' <path>` is a quick view of order) and check:

- **Execution order:** `execution_count` rises top to bottom with no gaps or resets; a cell run out of order means the saved state is not a result (`rules/notebooks.md`).
- **Outputs:** large dataframes, images, or long logs. Embedded images (`image/png`) are the usual weight.
- **Paths:** hard-coded absolute local paths; config should come from the environment.
- **Secrets:** tokens, keys, or passwords in cells, apart from values read via `os.environ`.
- **Stale markdown:** markdown that refers to a name or result no longer in the code cell after it.
- **Shape:** the conclusion is in the first cell, and the notebook asks one question.
- **Dead cells:** cells that define names nothing later uses, or that were replaced by a module function (`rules/notebooks.md`: reusable logic moves into a module with tests).

Report grouped by those headings.
