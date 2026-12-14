---
name: eda
description: >-
  Run a standard EDA report on a CSV, Parquet, JSON, or Feather file. Usage: /eda <path>
  [target=<column>]
---

Run a standard EDA report on: $ARGUMENTS

No argument: report on the dataset the conversation is about, else the data path in `docs/ml_spec.md` (the training split once a split exists), with the spec's target. If neither names one file, ask for the path.

Examples:
- `/eda`
- `/eda data/train.parquet`
- `/eda data/train.parquet target=churned`

Parse the arguments: the first token is the file path; a `target=<col>` token names the target column for correlation analysis.

Run:

```bash
uv run --project "${CLAUDE_PLUGIN_ROOT}" python "${CLAUDE_PLUGIN_ROOT}/skills/eda/scripts/eda_report.py" <path> [--target <col>]
```

The script prints a markdown report: schema, nulls, duplicates, numeric summary (with skew flags), categorical cardinality, and — if a target is given — its distribution, top correlations, and a possible-leakage flag for any feature correlated ≥0.95 with the target.

The report is a baseline, not the whole analysis. It covers per-column summaries and pairwise correlation with the target. It does not see joins, time effects, group structure, nonlinear relationships, or leakage below the 0.95 flag. Present the output, call out what warrants it (a leakage flag, a constant column, a target that wasn't found), then say what it cannot see for this dataset and run one or two follow-ups worth the cost (a plot of the top features against the target, a split by time or group, missingness by target). If you found nothing further, say so. Thresholds in the report are defaults, not rules.

Once a split exists, run this on the training split only. Use a full-data run just for schema, nulls, and grain checks that don't drive modeling choices; don't use val or test rows to pick features, thresholds, or transforms.

For significance tests on what the report shows (is this column normal, does the target differ by group, is this correlation real), run `/stat-test`.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 2 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
