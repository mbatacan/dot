---
name: how
description: >-
  Explain how a subsystem, pipeline, or code path works before changing it: entry points, data flow,
  owners, and where a change should live, with file:line citations. Read-only. Use before a
  non-trivial change in unfamiliar code. Usage: /how <subsystem, file, or question>
---

Explain how this works: $ARGUMENTS

No argument: explain the code under discussion, else the code the current diff touches. If neither points at one subsystem, ask which.

Examples:
- `/how`
- `/how src/churn/scoring/`
- `/how where does the train/test split happen`

Read the code; do not change anything. The first token(s) name the subsystem, file, or question.

1. Find the entry points (CLI, job, endpoint, notebook cell, scheduled task) and follow the data from there to where it is written or returned.
2. For data and ML code, name the grain of each table or frame, where the split happens, and which transform code serving reuses.
3. Say who calls it and what it calls, one hop each way.
4. Say where the change you were asked about should live, and what already does something similar.

Cite `file:line` for every claim. Mark anything inferred rather than read as inferred. End with what you did not look at.
