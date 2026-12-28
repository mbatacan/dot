---
paths:
  - "**/*.ipynb"
---

# Notebook Standards

- Notebooks are for exploration and communication. Logic worth reusing moves into a module with tests.
- Restart and run all top to bottom before sharing. Out-of-order execution state is not a result.
- No secrets, tokens, or hard-coded absolute paths in cells. Read config from the environment.
- Clear large outputs (dataframes, images) before committing. Keep outputs small or none.
- One notebook, one question. Put the conclusion in the first cell.
- Use `/clean notebook` to audit.
