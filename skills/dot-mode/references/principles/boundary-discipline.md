# Boundary discipline

Validate at the edge, trust inside.

- Check schema, nulls, and ranges where data is loaded (file, table, API), and fail loudly there.
- Inside the pipeline, trust the types and do not re-check.
- Keep pure logic apart from I/O so it can be tested without a cluster.

Rule behind it: fail loud in `~/.claude/CLAUDE.md` section 5.
