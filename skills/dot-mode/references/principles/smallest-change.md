# Smallest change

Pick the smallest diff that solves the problem. Do not add a layer, option, or abstraction the task did not ask for.

- Reuse what exists before adding a helper.
- A one-caller wrapper gets inlined.
- Unrelated cleanup goes in its own change.

Rule behind it: `~/.claude/CLAUDE.md` sections 2 and 3. `/clean code` finds the cuts.
