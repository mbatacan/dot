---
name: mlflow-compare
description: >-
  Compare MLflow runs and recommend which to keep or what to rerun: whether they are comparable, what
  actually made the difference, and which results to distrust. Usage: /mlflow-compare
  <experiment-name-or-runs.csv> metric=<name> [mode=max|min] [top=<N>] [train_metric=<name>]
---

Compare runs for: $ARGUMENTS

No argument: use the experiment and the primary metric named in `docs/ml_spec.md`. If the metric is not stated, ask for it.

Examples:
- `/mlflow-compare`
- `/mlflow-compare churn-xgb metric=val_auc`
- `/mlflow-compare runs.csv metric=val_rmse mode=min top=5 train_metric=train_rmse`

The first token is an MLflow experiment name, or a CSV or Parquet export of `mlflow.search_runs()`. `metric=` is required, without the `metrics.` prefix. `mode=` says whether higher or lower is better; work it out from the metric if it is not given, and say which you used.

Read a live experiment with `mlflow.search_runs()` from the project's own environment, with `MLFLOW_TRACKING_URI` set. If the server cannot be reached, report the error as it is and stop.

## Are they comparable?

Settle this before ranking. Runs compare only if they share the data version, the split, and the metric's definition. Where one of these was not logged, say so: the ranking is then a guess. Set aside runs that failed or never finished, and say how many.

## What made the difference?

Show only the params that vary across the top runs. Then look for what explains the score: one param that tracks it, a pair that only works together, or nothing at all. Runs that differ in several things at once cannot show which one mattered, so name the run that would.

## Which results to distrust?

The best score is the likeliest to be wrong. Look harder at:

- a score that is too good for the problem (AUC above 0.99, or an error near zero);
- a wide gap between training and validation (0.05 on an AUC-like metric is a common alarm);
- no seed logged, or a single seed;
- a lead smaller than the spread between seeds or folds. That is a tie: prefer the simpler or cheaper model;
- a winner picked from very many tries, which is partly luck.

Use `/stat-test models` on per-fold scores when the choice matters.

## Report

A short table of the top runs, the params that mattered, the runs you distrust and why, and one recommendation: keep this run, or rerun these first. Promotion goes through `/model-eval` on held-out data. Name runs by what they are ("depth 6, target encoding"), with the link behind the name.

## Definition of done

1. Data version, split, and metric definition are confirmed the same, or the gap is stated.
2. The number of runs read, and the number set aside with reasons, are given.
3. The lead over second place is compared with the spread across seeds or folds, or the report says no spread was logged.
4. The winner was checked against every item in the distrust list.
5. The recommendation names one run to keep or the exact runs to do next.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun. In the reply, say in one line how many passed, and name only those that failed or could not be checked.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 4 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
