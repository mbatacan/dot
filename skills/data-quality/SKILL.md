---
name: data-quality
description: >-
  Run standard data quality checks on a table or file — row counts, key uniqueness, null ratios,
  dtype stability, and schema diff. Usage: /data-quality <path-or-table> [key=<col>]
  [expected_rows=<N>]
---

Run data quality checks on: $ARGUMENTS

No argument: check the dataset the conversation is about, else the data path in `docs/ml_spec.md`, with the key and row count the spec states. If neither names one file, ask for the path.

Examples:
- `/data-quality`
- `/data-quality data/raw/orders.parquet`
- `/data-quality data/raw/orders.parquet key=order_id expected_rows=120000`

Parse the arguments: the first token is the file path or table name; `key=<col>` names the primary key column; `expected_rows=<N>` is the expected row count for the deviation check.

Run:

```bash
uv run --project "${CLAUDE_PLUGIN_ROOT}" python "${CLAUDE_PLUGIN_ROOT}/skills/data-quality/scripts/dq_checks.py" <path> [--key <col>] [--expected-rows <N>]
```

If no schema snapshot exists yet at `schemas/<filename>.json`, the script says so and offers to create one — re-run with `--save-schema` if the user wants a baseline saved.

Present the script's output. Thresholds are defaults, not rules: >5% null on a column is FAIL, 1–5% is WARN, and row count deviation >10% from `expected_rows` is FAIL. Say when a default doesn't fit the data (a column that is legitimately sparse, a table that grows fast). The checks cover nulls, duplicates, keys, row counts, and schema; they don't check value ranges, referential integrity, or freshness, so say which of those matter here and look at them with a query. Close with a short "Action Items" list for any FAIL/WARN.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 2 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
