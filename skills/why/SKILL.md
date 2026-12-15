---
name: why
description: >-
  Find out why code, a threshold, a column, or a design is the way it is, using git history, blame,
  and PR discussion, and cite the evidence. Read-only. Use before removing or rewriting something
  whose purpose is unclear. Usage: /why <file, symbol, or behaviour>
---

Find out why: $ARGUMENTS

No argument: ask about the code or value under discussion. If nothing specific is, ask what.

Examples:
- `/why`
- `/why src/churn/features/build.py:42`
- `/why the 0.35 threshold in score.py`

Read history; do not change anything.

1. Locate the lines, then `git blame -L` them and `git log -S '<string>'` or `git log -L` for when they appeared.
2. Open the commit message and its PR (`gh pr view <n>` / `gh pr list --search <sha>`, or `glab mr view <n>` / `glab mr list --search <sha>`) for the stated reason and review discussion.
3. If Slack, Drive, or issue-tracker tools are connected, search them for the same terms.
4. Check whether a test, doc, or MLflow run records the reason.

Answer with the reason and the evidence: the commit subject or PR title as a link, and the quote. If history shows no reason, say "no recorded reason found" and what was searched, rather than guessing a plausible one. Say whether the reason still applies.
