---
name: deslop
description: >-
  Find stock phrases, filler, narrating comments, and unsupported claims in prose, code comments,
  and ML write-ups; propose rewrites and apply on approval. Use before a commit or PR, or on any
  text written for other people. Usage: /deslop [path | diff]
---

Deslop: $ARGUMENTS

No argument: use the files changed on this branch against the default branch, and only their changed lines.

Examples:
- `/deslop`
- `/deslop docs/ml_spec.md`
- `/deslop notebooks/`

The first token is a file or directory.

1. Get the text in scope: changed lines from `git diff <base>...HEAD -U0`, or the named files. Comments and docstrings in `.py` files, markdown cells in notebooks, and `.md` files count; code does not.
2. Read it against the rules, which have stable ids to cite:
   - prose: `references/prose.md`
   - code comments and workarounds: `references/code.md` (the numbers come from `/trim`)
   - ML and data science claims: `references/ml.md`
3. Propose rewrites as a list: `file:line`, rule id, before, after. A claim with no number gets a question ("what is the number?"), not an invented one.
4. Apply only what the user approves. Re-read the result once for meaning that the rewrite changed.

Write the rewrite plainly, per `rules/concise.md`. Do not touch quoted text, code, or old lines outside the diff.
