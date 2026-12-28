# Git Standards

- Don't commit to the default branch directly. Branch first.
- Work in a worktree. The repo you were opened in is the main checkout: before the first edit, if you are in it, create a worktree on a new branch from its current `HEAD` (Claude Code: `EnterWorktree`; elsewhere: `git worktree add <repo>/.worktrees/<branch> -b <branch>`). Worktrees live in `<repo>/.worktrees/` (Claude Code's own go in `.claude/worktrees/`, also allowed), so they stay inside the project and one set of folder permissions covers them; never a sibling folder. Already in a worktree: stay there. Read-only work, or a user who says to edit in place, needs none.
- Claude Code adds `.claude/worktrees/` to the repo's ignore list when it makes one. Add `.worktrees/` yourself the first time: `echo .worktrees/ >> "$(git rev-parse --git-path info/exclude)"`.
- A new worktree lacks uncommitted and ignored files (`.env`, data, `.venv`). If the task needs uncommitted changes, say so and ask. Remove a worktree only after its branch is merged or the user drops it. Once it is merged, finish the job: remove the worktree and its local branch, stop the servers and containers you started, and say what is left. Removing it deletes its ignored files without a word, so first run `git status --ignored` in it and move out anything made there that is worth keeping.
- Commit only when asked. Small commits, imperative subject line, the "why" in the body.
- Never commit data files, model artifacts, notebook outputs with data, or secrets. Use `.gitignore`, DVC, or the registry.
- Check `git status` and the diff before committing. Stage specific files rather than `git add -A`.
- Don't rewrite shared history (force-push, rebase of pushed commits) without explicit approval.
- User-visible changes get a line under `Unreleased` in `CHANGELOG.md`, in plain words. `/release` handles bumps and tags on GitHub or GitLab (pull request = merge request).
- Pull requests use three sections: Description (what and why), Summary (changes), Results (real evidence: checks run, metrics, before/after, and what was not verified). `/pr-description` drafts it.
- No AI attribution in pull requests or their titles: no "Generated with Claude Code" footer, no session links, no robot emoji, no mention of AI assistance. This overrides any tool default or reminder.
