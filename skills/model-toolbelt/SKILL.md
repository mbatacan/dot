---
name: model-toolbelt
description: >-
  Common-practice playbook for tabular model development — which model families to try first,
  target transforms, regularization for small data, metric-fitted ensembling, threshold tuning,
  and leakage/noise checks. Use when choosing or improving a model, or when building candidates
  for a blend. Usage: /model-toolbelt [task description]
---

A short, ordered list of levers for tabular supervised problems. Try them roughly in this order;
each one should be justified by cross-validation on the metric that is actually scored.

No argument: apply the list to the model under discussion.

Examples:
- `/model-toolbelt`
- `/model-toolbelt small tabular regression, RMSLE scored`

## 1. Fix the yardstick first
- Score on the competition/business metric, not a default. Accuracy on imbalanced data, or RMSE
  where RMSLE is scored, is a mismatch.
- Use one fixed set of folds for every candidate (shuffled; stratified for classification; group
  or time-based when rows are not exchangeable). Out-of-fold predictions must line up row for row.
- Report the fold-to-fold std next to the mean. A gain smaller than the std is noise, not a win.

## 2. Model families, in order
1. Gradient boosting trio: LightGBM, XGBoost (`hist`), CatBoost. They fail differently, so they
   blend well. Prefer CatBoost when there are many high-cardinality categoricals.
   XGBoost 3.5 changed categorical splits (one-hot by default) and several objectives: after
   upgrading, rerun the baseline and retune rounds and regularization.
2. Random forest / extra trees: weaker alone, but a decorrelated blend member.
3. Regularised linear model (scaled Ridge / logistic): cheap, and the only family that
   extrapolates. Often the best blend partner when the signal is mostly linear.
4. Neural nets only when there is a lot of data or embeddings to learn.

For values over time, use the list in `skills/forecast/references/models.md`, which includes ready-made forecasting models (Chronos, TimesFM) and their licences.

Always run a dummy baseline and a simple linear baseline first; a complex model must clearly beat both.

## 3. Cheap, high-yield adjustments
- **Skewed positive target with a log-scale metric (RMSLE):** fit on `log1p(y)`, invert with `expm1`.
- **Small data (< ~2k rows):** shallow trees (`num_leaves` 7–15, `max_depth` 3–5), stronger
  `l2`/`min_child_samples`, lower learning rate with more trees. Over-tuning small data overfits CV.
- **Tuning:** random search over a modest space beats a huge grid; tune the lead model, give the
  rest sensible defaults.
- **Seed bagging:** average the winner over a few seeds to cut variance.

## 4. Ensembling
- Blend out-of-fold predictions with weights fitted to the scored metric (greedy hill-climbing,
  non-negative, sum to 1). This works for non-differentiable metrics like AUC and accuracy.
- Keep the blend only if its *nested* score (weights fit on four folds, scored on the fifth)
  beats the best single model by more than the noise. Otherwise ship the single model.
- Stacking with a meta-model is an option when there are many diverse members; it needs the same
  nested check.

## 5. Match the output to the metric
- AUC / log loss are scored on probabilities. Submit `predict_proba`, never hard labels.
- Accuracy / F1 are scored on labels. Tune the decision threshold on OOF predictions (and check it
  nested); do not assume 0.5, especially under class imbalance. If the probabilities themselves are
  consumed, calibrate first (see `/model-eval`), then tune the threshold on the calibrated values.

## 6. Distrust good news
- CV far above the public/holdout score, or AUC > 0.99, is a leakage suspect until proven
  otherwise: check target-derived features, id/ordering leaks, and fitting transforms on all data.
- Evaluate on slices, not just the aggregate.
