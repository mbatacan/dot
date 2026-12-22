# Opening a PR

1. You are in a worktree, the branch is not the default branch. Tests, `ruff check`, and `ty check` are green.
2. `/review` the diff (`/ml-review` for training, eval, or feature code; `/sql-review` for SQL), then `/clean code` and apply the cuts you agree with.
3. `/clean prose` on any prose the diff adds (docs, docstrings, PR text).
4. `/docs drift` if the diff touches code a doc describes.
5. `/pr-description` for the body. Results hold real output, not claims. For DS/ML work, open each artifact first; Results starts with the artifacts table.
6. Find the host with `git remote get-url origin`: GitHub uses `gh pr create` (pull request), GitLab uses `glab mr create` (merge request).
7. Confirm with the user before pushing or creating it.

Check: the Results section names what was run and what was not verified.
