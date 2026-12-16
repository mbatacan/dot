---
name: model-dev
description: >-
  Scaffold baseline-first model development — dummy baseline, simple baseline, Pipeline-wrapped
  CV, hyperparameter search against a locked test set, MLflow logging. Usage: /model-dev
  <description-or-path>
---

Develop a model for: $ARGUMENTS

No argument: develop for the task, target, and split in `docs/ml_spec.md`. With no spec, ask for the task and target.

Examples:
- `/model-dev`
- `/model-dev data/train.parquet`
- `/model-dev binary churn classifier on the features table`

If a data path or existing training script is referenced, read it first. If this is a fresh start, confirm the task type (classification/regression/ranking/time-series) and the split strategy before writing code — check whether `/ds-ml-planning` has already been run for this project; if not, consider running it first to settle framing and split strategy. The split has to match how new rows arrive: `skills/ds-ml-planning/references/validation.md`. For a forecast, use `/forecast` for the test and the baselines.

## Step 1: Baseline first, always

Follow `references/template.md`: a dummy baseline, then a simple linear/tree baseline, before anything more complex. Report both scores before building anything fancier — if a complex model doesn't clearly beat the simple baseline, that's a signal to revisit features or framing, not to try a bigger model. As a pipeline sanity check, confirm the model can overfit a tiny batch. Compare candidates on the same split with a comparable tuning budget. When ranking candidates or claiming a model beats the baseline, run `/stat-test models` on the per-fold scores and report the effect size, not just the mean gap.

## Step 2: Pipeline-wrapped cross-validation

Preprocessing (scaling, encoding, imputation — see `/feature-engineering`) goes inside the `Pipeline`, not applied before CV. This is the most common leakage source in "already fit on the whole dataset before splitting" reports from `/ml-review`.

## Step 3: Hyperparameter search

Search against CV, evaluate the locked test set exactly once at the end. Track how many times the test set has been touched — more than once and it's no longer a valid test set.

For sustained improvement of one metric, follow `references/hillclimb.md`: a frozen harness, one change per attempt, keep only gains that clear fold noise, and the test set untouched until the end.

## Step 4: Track runs

Log params, CV score, test score, and the fitted model via MLflow (or the project's existing tracker — check for `mlflow`, `wandb` in dependencies first, don't introduce a second tracker).

## Step 5: Report

Baseline scores, chosen model's CV and test scores, best hyperparameters, and the run's tracking URL. Suggest next steps only if asked — this skill's job is to get a properly-validated model trained, not to speculate about future work.

## Definition of done

1. Dummy and simple baseline scores are in the report, on the same split as the chosen model.
2. Preprocessing is inside the Pipeline (grep the training script for fit calls before `cross_val`).
3. The seed is set and appears in the MLflow run's params.
4. The test set was read once: the count is stated and matches the decision log.
5. The model's gain over the simple baseline is tested with `/stat-test models` and an effect size is reported.
6. The MLflow run id resolves and shows params, CV score, test score, and git SHA.
7. A CV score above 0.99 AUC, if present, has a leakage explanation next to it.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun, then report one line of pass or fail with its evidence, plus anything not verified.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 4 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
