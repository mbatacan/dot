---
name: mlflow-compare
description: >-
  Compare MLflow runs — rank by a metric, show which params actually differ, and flag suspicious
  runs (too-good metric, train/val gap, missing seed, failed). Usage: /mlflow-compare
  <experiment-name-or-runs.csv> metric=<name> [mode=max|min] [top=<N>] [train_metric=<name>]
---

Compare runs for: $ARGUMENTS

No argument: use the experiment and the primary metric named in `docs/ml_spec.md`. If the metric is not stated, ask for it.

Examples:
- `/mlflow-compare`
- `/mlflow-compare churn-xgb metric=val_auc`
- `/mlflow-compare runs.csv metric=val_rmse mode=min top=5 train_metric=train_rmse`

The first token is an MLflow experiment name, or a CSV/Parquet export of `mlflow.search_runs()`. `metric=` is required and is the metric name without the `metrics.` prefix.

## Step 1: Run the comparison

From a file export:

```bash
uv run --project "${CLAUDE_PLUGIN_ROOT}" python "${CLAUDE_PLUGIN_ROOT}/skills/mlflow-compare/scripts/compare_runs.py" <runs.csv> --metric <name> [--mode max|min] [--top N] [--train-metric <name>]
```

From a live experiment, add `--group mlflow` after `uv run` (and make sure `MLFLOW_TRACKING_URI` is set; Databricks users also need workspace auth). If the tracking server is unreachable, report the error as it is. Don't fall back to guessing from memory.

## Step 2: Read the output critically

- The best metric is not automatically the best run. Check the "Suspicious runs" section first, since a leaked run will always rank first.
- The params table shows only what varies across the top runs, which is the actual signal about what moved the metric. If one param explains the ranking, say so.
- If the top runs differ by less than the run-to-run noise (same params, different seeds), call it a tie instead of crowning a winner.
- Confirm all compared runs used the same data version and split. If that is not logged as a param or tag, flag it.

## Step 3: Report

Top runs in a short table, the params that mattered, suspicious runs with reasons, and one recommendation: which run to promote, or what to rerun first (e.g. seeds, a clean split) before deciding. Promotion itself goes through `/model-eval` on the held-out set.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 4 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
