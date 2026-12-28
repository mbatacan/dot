# Shipping

For landing a PR or a stack of them.

1. Green checks are not enough. Verify each PR on its own: diff read, tests run, Results true.
2. Land in order from the root. A PR whose base has not landed waits.
3. Confirm with the user before each merge, tag, or deploy.
4. After a merge, retarget the next PR onto the default branch and rerun its checks.
5. Once a branch is merged, remove its worktree (`git worktree remove <path>`). Cutting a version: suggest `/release` (the user runs it).
6. After deploy, `skills/deploy/references/verify-artifact.md`.

Check: the default branch is green after the last merge.
