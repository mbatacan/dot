---
name: tidy
description: >-
  Audit an existing repo against the dot rules (tooling, hygiene, docs, CI, code), rank what is off,
  and fix it in separate branches per group after approval. Use to bring an older repo up to
  standard. Usage: /tidy [path]
disable-model-invocation: true
---

Tidy the repo at: $ARGUMENTS

No argument: tidy the current directory's repo.

Examples:
- `/tidy`
- `/tidy ~/git/old-project`

The first token is the repo path. This changes a repo the user may not have touched in a while, so nothing is applied without approval.

1. Audit the repo against `references/checklist.md`. This only reads.
2. Look past the checklist: a leaky split, an ML notebook with the conclusion buried, SQL built from strings. Use `/ml-review` or `/sql-review` when there is ML or SQL code.
3. Report a ranked list per group: the finding, the rule behind it (`rules/*.md`), effort S/M/L, and the skill that fixes it (`references/fixes.md`).
4. Ask which groups to apply. Work one group per branch and per commit, so each can be reviewed or dropped alone. Never commit to the default branch.
5. After each group, run the project's tests, `ruff`, and `ty`. Stop on a failure and say what broke.
6. Finish with a table of what changed and what was left, and `/pr-description` for each branch.

Never delete data, model files, or history. A tracked data file or secret is reported with the steps (untrack, ignore, rotate the secret) and waits for the user.
