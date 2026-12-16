---
name: model-eval
description: >-
  Evaluate model predictions — task-appropriate metrics, baseline comparison, calibration,
  per-slice/subgroup breakdown, and worst-error analysis. Usage: /model-eval <predictions.csv>
  [slice=<column>]
---

Evaluate: $ARGUMENTS

No argument: use the predictions file written most recently in this session, else the one named in `docs/ml_spec.md`. If none exists, export held-out predictions first.

Examples:
- `/model-eval`
- `/model-eval outputs/predictions.csv`
- `/model-eval outputs/predictions.csv slice=region`

Requires an exported predictions file (CSV or Parquet) with `y_true`, `y_pred`, and optionally `y_prob` (for calibration) and a slice/subgroup column. If the user only has a live model object, first export predictions on the held-out set to a file.

## Step 1: Decide what good means, then measure

Say what decision the model feeds, which mistakes cost most, and which groups must not be failed. That picks the metric, the slices, and the baseline, before any number is seen. Check too that the scored rows look like live use (`skills/ds-ml-planning/references/validation.md`); a good score on the wrong rows means nothing.

The script below is one tool. Use it for the standard metrics and calibration, where a small mistake gives a wrong number that looks right. It knows only a few metrics: compute the one the decision needs (cost, precision at the top k, error in the units users feel) with the project's own metric code, and add the plots that show where the model fails.

```bash
uv run --project "${CLAUDE_PLUGIN_ROOT}" python "${CLAUDE_PLUGIN_ROOT}/skills/model-eval/scripts/eval_report.py" <predictions_file> [--slice-col <column>] [--task classification|regression] [--out <plot dir>]
```

The script auto-detects classification vs. regression from `y_true`, computes the appropriate metrics (accuracy/precision/recall/F1, or RMSE/MAE/R²), calibration metrics (Brier, Brier skill, log loss, ECE), decile buckets, and a reliability plot (`reports/model_eval/reliability.png`) if `y_prob` is present (binary `y_true` in {0, 1} and probabilities in [0, 1], otherwise it raises), a per-slice breakdown if a slice column is given, and the 10 worst-error rows.

## Step 2: Compare against baseline

If a baseline's predictions are available (dummy/simple model from `/model-dev`), run the same script against them and compare. A complex model that doesn't clearly beat baseline on the metric that matters is a red flag worth surfacing, not a footnote.

## Step 3: Judge the metric choice

Before trusting the numbers: is the chosen metric actually the right proxy for the business decision? Accuracy on an imbalanced target is a classic mismatch — check the class balance and prefer F1/AUC/PR-AUC when it's skewed. State this explicitly if the metric looks mismatched to the task, rather than only reporting the number. If the output drives a yes/no action, the operating threshold should come from the false-positive vs. false-negative cost and be chosen on validation data, not the test set.

## Step 3b: Calibration (when `y_prob` is present)

Read `reliability.png` and say what it shows: over- or underconfident, S-shaped, or fine. Then say whether the probabilities are consumed downstream. If yes, use ECE and Brier skill to decide whether to calibrate. If only the ranking is used, say "ranking only, calibration not needed". When a calibrator is added, it is fit on held-out data, and the threshold is re-picked afterward. Read `references/calibration.md` for the methods and the leakage rules.

## Step 4: Investigate slices and worst errors

If any per-slice metric diverges meaningfully from the overall number, flag it — that's often a fairness or coverage issue, not noise. Check the `n=` first: a slice with few rows can't support a conclusion either way. Look at the worst-error rows for a pattern (one feature value, one time range, one data source) rather than treating them as independent noise.

## Step 5: Report

Metrics, calibration verdict (calibrated / needs a calibrator / ranking only), per-slice table (accuracy and calibration), and worst-error pattern (if any). End with a concrete recommendation (ship / needs more work / needs a different metric) rather than just the raw numbers — that's the point of an evaluation, not just a metric dump.

Before reporting a number or a comparison, work through `references/metric-checklist.md` (why not higher, same effort per side, too good, did it run as intended, spread, does it matter). When a slice gap or a model-vs-baseline gap is part of the claim, test it with `/stat-test groups` (slices) or `/stat-test models` (paired comparison) and report the effect size, not just the difference.

## Definition of done

1. Every metric in the report traces to a script's output or to named project code.
2. A baseline row is present, scored on the same rows.
3. The slice table's row counts sum to the total row count.
4. A slice with fewer than 30 rows is marked as too small to judge.
5. If `y_prob` exists, the reliability plot file exists and the report states a calibration verdict.
6. The threshold's source (validation or cost) is stated, and the test set was not used to pick it.
7. A model-vs-baseline or slice gap claim has a `/stat-test` result with an effect size.
8. The metric-checklist questions are each answered in one line.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun, then report one line of pass or fail with its evidence, plus anything not verified.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 5 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
