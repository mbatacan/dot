# Feature audit

The audit is first-pass evidence. It does not decide anything. Run it, then go further where the data warrants, and state every default you used.

## Reading the results

| Result | What it tells you | What to do next |
|---|---|---|
| Correlation heatmap | Which features move together | Near-duplicates split importance; keep one on purpose, or group them for ablation |
| Target correlation | Monotone relation with the target | A rank correlation misses nonlinear and interaction effects; plot the top features against the target |
| Each feature alone (>= 0.95) | One column nearly predicts the target by itself | Ask when it is known and how it is computed. A real signal and a leak look the same here |
| Full model very high, no solo suspect | Several features together encode the target | Refit without each feature; see "Combination leakage" below |
| Model without the solo suspects | The same model with the suspects removed (nothing is dropped from your data) | One dominant leak can hide a second problem. If it is still near 1.0 with no solo suspect, look for combination leakage |
| Permutation importance | What the fitted model relies on | A feature with ~0 importance may be redundant, not useless; check its twins |
| Ablation (one-at-a-time refit) | Cost of removing each feature, by CV | Drop one at a time and re-run. It is a review aid, not a gate |

## Leakage across the lifecycle

Check each stage for what a feature could know that it will not know at prediction time:

| Stage | How leakage gets in | Check |
|---|---|---|
| Collection | Field filled in after the outcome (status, resolution, claim paid) | Ask when the field is written; compare its null rate by outcome |
| Join | Table joined on a key that carries future rows, or the label's own table | Join with an as-of date; compare row counts before and after |
| Split | Duplicates, repeated entities, or time overlap across train and test | Group or time split; check for exact duplicate rows |
| Transform | Scaler, imputer, encoder, or selector fit on all rows; rolling windows without a shift | Fit inside the `Pipeline` on train only; re-scan engineered features |
| Target-derived | Target encoding, group means, or counts that include the row's own label | Compute out-of-fold |
| Selection | Features picked using validation or test rows | Select inside CV on train only |
| Serving | A feature available in batch history but not at request time | Compare the training definition with what the serving path can fetch |

## Combination leakage

No single column leaks, but a pair or group does. Typical shapes: a numerator and a denominator whose ratio is the label; an id plus a timestamp that identifies the row; two fields whose XOR or difference is the target; a one-hot group that sums to the label.

1. Refit with each feature removed and sort by change. Features that cost a lot together but little alone are a group.
2. Fit the top two or three features alone and score them. A tiny set that nearly matches the full model is the suspect.
3. For each member, ask the "known at prediction time?" question again, as a group.

## Ablation

- It costs features x CV fits, so do it once, review the table, and record the decision in the feature spec. Re-run it after the feature set changes a lot, not on every edit.
- Correlated features cover for each other: removing either looks free, removing both is not. Group near-duplicates.
- On wide tables, pre-filter to the top ~30 by permutation importance or solo score first, then ablate those.
- A change inside the fold spread is "no measurable effect", not "safe to drop".

## Going further

- Try a random forest or a linear model to see whether conclusions depend on the model family.
- Use a time split or group split when rows are not independent. For panel data, hold out the last 25% by time and remove earlier rows of any group that also appears in the holdout, so no group is on both sides. This answers "does it generalize to unseen groups"; for forecasting known groups, split by time alone.
- SHAP for direction and interactions; partial dependence on the top features.
- `/drift-check` for stability, and `/stat-test correlate` when you need tests and corrections, not plots.
