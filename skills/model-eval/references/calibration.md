# Calibration

A calibrated model's predicted probabilities match observed frequencies: among rows scored 0.7, about 70% are positive. `/model-eval` reports Brier, ECE, log loss, decile buckets, a reliability plot, and calibration per slice.

## When it matters

- **Matters:** probabilities are consumed. Examples: a threshold set from error costs, expected-value calculations, risk scores shown to people, comparing scores across groups or models.
- **Doesn't matter:** only the ranking is used (AUC, top-k selection). Say "ranking only, calibration not needed" in the report.

## Reading the output

- Curve below the diagonal: overconfident (predicts higher than observed). Above: underconfident.
- Flat S-shape: sigmoid distortion, typical of boosted trees, SVMs, and naive Bayes.
- `brier_skill <= 0`: no better than always predicting the base rate.
- ECE depends on the bin count (the label says how many). Compare ECE only at equal bins and similar n.
- A low overall ECE can hide one bad slice. Read the per-slice lines.

## Fixes

| Method | Use when | Notes |
|---|---|---|
| Platt / sigmoid (`method="sigmoid"`) | Small calibration set, S-shaped distortion | Two parameters; hard to overfit |
| Isotonic (`method="isotonic"`) | Roughly 1k+ calibration rows | Flexible; overfits and produces plateaus on small data |
| Temperature scaling | Neural nets with logits | One parameter; doesn't change the ranking |

```python
from sklearn.calibration import CalibratedClassifierCV, FrozenEstimator

# Calibrate with internal CV on the training data (refits the estimator per fold)
calibrated = CalibratedClassifierCV(estimator, method="sigmoid", cv=5).fit(X_train, y_train)

# Or: a fitted estimator plus a dedicated calibration split (never the test set)
calibrated = CalibratedClassifierCV(FrozenEstimator(fitted), method="isotonic").fit(X_cal, y_cal)
```

`cv="prefit"` is removed in current scikit-learn; use `FrozenEstimator`. Since scikit-learn 1.10, `method="sigmoid"` calibrates the logits of `predict_proba`, so refit calibrators and re-check them after upgrading.

## Leakage hygiene

- Fit the calibrator on CV folds or a dedicated calibration split. Never on the test set, and never on the model's own training predictions (they are overconfident, so the calibrator learns nothing useful).
- Keep the calibrator in the same `Pipeline` or model artifact that serving loads, so train and serving apply the same mapping.
- Re-check calibration on a split the calibrator never saw. The test set is touched once, after the calibrator is frozen.
- Time-dependent data: calibrate on a window after the training window, not a random sample.

## Order of operations

1. Pick and fit the model.
2. Calibrate on held-out data.
3. Choose the decision threshold on validation data, on the calibrated probabilities.

Calibrating moves where a given threshold falls, so a threshold chosen before calibration has to be re-picked.

## Slices

One global calibrator can't fix a slice-specific error. If a slice has a high ECE and enough rows to trust (check `n=`), options are a per-slice calibrator, a feature that captures the slice, or reporting the gap as a known limitation.

## After deploy

When labels mature, run `/model-eval` on the recent window. A rising ECE or Brier with a stable ranking metric means recalibrate (refit the calibrator only) before a full retrain. A falling ranking metric means the model itself degraded.

## Further reading

Pointers only; not summarized here.
- Geoff Pleiss's `temperature_scaling` implementation on GitHub.
- Lee Richardson and Taylor Pospisil's blog post on why calibration matters and how to calibrate neural networks.
- `sklearn.calibration.CalibratedClassifierCV` and `calibration_curve` in the scikit-learn docs.
