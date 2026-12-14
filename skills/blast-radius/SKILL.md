---
name: blast-radius
description: >-
  Work out what a change could break outside its diff: callers, downstream tables and jobs, shared
  feature definitions, the serving path, and exported Codex/OpenCode copies. Read-only; prove the
  key safety fact by running code. Use before shipping a change to shared code. Usage:
  /blast-radius [diff, branch, or file]
---

Assess the blast radius of: $ARGUMENTS

No argument: use the current branch's diff against the default branch.

Examples:
- `/blast-radius`
- `/blast-radius src/churn/features/build.py`
- `/blast-radius feat/new-encoder`

Do not change anything.

1. List what the diff changes in behaviour, not just in text: signatures, defaults, output columns or dtypes, grain, thresholds, file formats.
2. For each, find consumers outside the diff: callers (`grep`), downstream tables, jobs, notebooks, feature definitions reused at serving, generated copies (`build/`, exported agents), and docs that state the old behaviour.
3. Pick the one fact that most needs to be true for this to be safe (for example "serving output is unchanged for existing inputs") and prove it by running code on real or realistic input. An argument is not proof.
4. Report: affected consumers with `file:line`, the fact you proved and how, and what you could not check. Rank by how hard a break would be to notice.
