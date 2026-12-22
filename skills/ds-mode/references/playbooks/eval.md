# Eval

Build or extend the harness that scores a model. `model-hillclimb.md` uses it; this builds it.

1. Freeze the split (time or group based) and the seed. Per `rules/ml.md`, touch the test set once per candidate.
2. Pick the metric from the decision it supports.
3. Add a dummy baseline and a simple baseline.
4. Report slices and fold spread, plus calibration if probabilities are used.
5. Check the harness separates a good model from a bad one (a shuffled-label model should score at chance).
6. Log params, metrics, data version, and git SHA to MLflow.

Check: a known-bad model scores badly. `/model-eval` runs it; `/model-test` turns the floor into a pytest gate.
