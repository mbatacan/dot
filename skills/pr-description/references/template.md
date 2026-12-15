# PR description template

Fill every section. Delete the guidance text. Keep the three headings exactly.

````markdown
## Description
<2-4 sentences. The problem or need, the approach at a high level, and anything a
reviewer must know before reading the diff. No file lists.>

## Summary
- <One meaningful change per bullet, grouped by area. Say why, not just what.>
- <...>

<Optional, only if they apply:>
**Decisions and trade-offs:** <what was chosen over what, and why>
**Out of scope / follow-ups:** <what this PR deliberately does not do>

## Results
| Check | Command | Outcome |
|---|---|---|
| Tests | `uv run pytest` | 86 passed |
| Lint | `uv run ruff check .` | clean |
| Types | `uv run ty check` | clean |

**Evidence:** <metrics, before/after, sample output. See guidance below.>

**Not verified:** <what was not run or could not be checked, and why. Write "nothing" only if true.>
````

## Evidence guidance by change type

- **Model or feature change:** a small table of metric vs. baseline (and vs. the previous model), the split and data version, seed, and a linked MLflow run with a readable label. Note slice results if a critical slice moved. Flag any result that looks too good.
- **Data pipeline or SQL change:** row counts before/after, uniqueness and null checks on the key, and a note on grain. State whether it was run against sample or full data.
- **Infra or deployment change:** the `kubectl --dry-run`, `databricks bundle validate`, or build output, and the rollback command.
- **Docs or refactor:** say that behavior is unchanged and what shows it (tests pass before and after).

## Rules

- Evidence is copied from real output. If it was not run, it goes under "Not verified".
- No attribution footer, co-author line, session link, or mention of AI assistance.
- Title: imperative, specific, under about 70 characters (e.g. "Add drift-check skill and PSI report").
