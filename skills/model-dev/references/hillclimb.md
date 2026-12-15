# Hillclimb: improving one metric against a target

A loop for sustained improvement of one number. A one-off tweak does not need it. The discipline is one change, one measurement, keep or revert.

## Set up once

1. **Fix the metric, its direction, and a stop rule.** The rule pairs a target with a floor on attempts ("at least +0.02 AUC and at least 10 attempts"), so one lucky early win cannot end the run. Use the user's numbers when given.
2. **Freeze the harness.** One command, one split (time or group split as the data requires), one seed set, one CV scheme. Record the baseline row first: dummy, then the simple model.
3. **Define the regression gate.** The checks that must stay green after every change: tests, the leakage audit (`/feature-engineering`), and any slice floor the project cares about.
4. **Open the decision log** (`skills/ds-flow/references/decision-log.md`) and log each attempt as an MLflow run too.

## Each attempt

1. State a hypothesis that names a mechanism ("income is missing for churners, so add a missing indicator"), not "try more trees".
2. Make that one change.
3. Measure on the frozen harness and run the gate.
4. Keep it only if the gain clears the fold noise (`/stat-test models`) and the gate is green. Otherwise revert the change in full. A tweak that might help is not kept.
5. Log the row either way: hypothesis, change, before, after, verdict, and a link to the run with a readable label.

## Rules

- The test set is not touched inside the loop. Touch it once at the end, for the final candidate.
- Several independent hypotheses can run in parallel, each on its own branch or worktree and its own MLflow run.
- On a plateau (several rejects in a row), change category: features, then data, then model family, then the framing. Combine near-misses, and re-read the error slices.
- Correctness and simplicity outrank the number. Revert a win that breaks the gate. Keep a simplification that holds the score.
- Stop when the rule is met, or when the remaining ideas are marginal. Do not relax the target to meet it. If stuck, say so rather than spin.

## Report

Metric and target, baseline to final with the delta and its CI, attempts run (kept vs reverted), each accepted change on one line, the decision log path, and the next idea you would try.
