# Work Profile

> Opt-in: `DOT_PROFILE=work ./install.sh` appends this to the generated Codex/OpenCode `AGENTS.md`. Not imported by `claude/CLAUDE.md`, so it never loads on a personal setup.

Spend subagents where they buy independence or speed.

- Review in parallel: after non-trivial ML or data changes, run `ml-reviewer` and `security-reviewer` (plus `sql-reviewer` when SQL changed) at the same time on the same diff. Merge their findings; disagreement between them is the signal.
- Fan out read-only exploration (many files, many tables) to subagents and keep only their conclusions.
- Run independent experiments (feature sets, hyperparameter families) as parallel subagents on a frozen split; compare on the same harness.
- Reviewers are read-only. Writing agents get one disjoint file set each; never two writers on the same files.
- Use the highest reasoning effort on reviewers; a review that misses a leak costs more than the tokens.
