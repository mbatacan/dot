# ML Code Review Checklist

### Data leakage (must fix if violated)
- [ ] Scalers, encoders, imputers, and feature selectors are fit **only on training data**, then applied to val/test
- [ ] No features derived from the target column (or from future information)
- [ ] Every feature is available at prediction time; rolling windows end before the prediction time
- [ ] No raw ID columns used as features (they invite memorization)
- [ ] For time-series: split is chronological, not random
- [ ] Cross-validation uses `Pipeline` (sklearn) or equivalent to prevent leakage inside CV folds
- [ ] No `fit_transform` called on the full dataset before splitting
- [ ] EDA, cleaning thresholds, and feature choices were made on the train split, not on val/test rows

### Reproducibility (must fix if violated)
- [ ] Random seed set for all sources of randomness: `random`, `numpy`, `torch`, `tensorflow`, dataset shuffling
- [ ] `torch.use_deterministic_algorithms(True)` or equivalent if GPU training
- [ ] Data loading order is deterministic (no unordered `glob`/`os.listdir` without sorting)
- [ ] Hyperparameters sourced from a config file or CLI args, not hard-coded magic numbers

### Split hygiene (must fix if violated)
- [ ] Test set not used during any part of model selection or hyperparameter tuning
- [ ] Stratification used for classification with imbalanced classes
- [ ] Validation set is held out from CV folds (not folded in)
- [ ] Row-level deduplication done before splitting (not after)
- [ ] Rows from the same entity (user, patient, device) don't straddle train and eval; use a group split
- [ ] Resampling and augmentation applied to the training split only; eval data keeps the real distribution
- [ ] Decision threshold chosen on validation data, not on the test set, and re-picked after any calibration
- [ ] Calibrator fit on CV folds or a calibration split, not on test and not on the model's own training predictions

### Metric choice (should fix)
- [ ] Accuracy not used alone for imbalanced classification — F1, AUC-ROC, or PR-AUC also reported
- [ ] RMSE alone not used for regression with outliers — MAE or MAPE also reported
- [ ] No train-set metric reported as the final result
- [ ] `roc_auc_score` called with correct `average` param for multiclass

### Eval-on-train bugs (must fix if violated)
- [ ] `model.predict` / `model.score` called on test/val data, not train data, for final metrics
- [ ] No accidental reuse of the same split variable for both train and eval (e.g., `X_train` used where `X_test` intended)
- [ ] Confusion matrix, classification report, etc., computed on held-out data

### Code quality — ML-specific
- [ ] No magic index numbers for feature columns — use named column lists
- [ ] Feature ordering consistent between training and inference (same column order)
- [ ] Model artifacts saved with the feature list / preprocessing pipeline attached
- [ ] `fit` not called during inference (inference-only path is clearly separated)
