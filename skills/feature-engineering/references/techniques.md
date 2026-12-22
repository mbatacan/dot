# Feature engineering techniques

Loaded on demand by `/feature-engineering`. Each section: when to use it, the default, and the trap. Everything learned from data (imputers, scalers, encoders, reducers, selectors) is fit on the training split only, inside the Pipeline.

## 1. Missing values
Checks and the options table are in `missing-values.md`.
- Starting point: `SimpleImputer(strategy="median")` plus `add_indicator=True` when absence may carry information. Tree models like LightGBM / XGBoost handle NaN natively.

## 2. Scaling and transforms
- Needed for linear, distance-based, and neural models; usually not for trees.
- Default: `StandardScaler`; `PowerTransformer` (Yeo-Johnson) or `log1p` for positive skew.
- Split first. Compute mean/std (or power-transform parameters) on train only, then apply that same fitted scaler to val, test, and serving. Persist it with the model.
- Trap: scaling before the split, and not watching for serving values far outside the training range.

## 3. Discretization
- Use only for domain thresholds or when validation shows a gain. It discards detail and creates sharp edges between nearby values.
- Default: `KBinsDiscretizer` with documented cut points.

## 4. Categorical encoding
- Low cardinality: `OneHotEncoder(handle_unknown="ignore")`.
- A real order: `OrdinalEncoder` with an explicit category order. Never give unordered categories arbitrary numbers.
- High cardinality: `TargetEncoder` (sklearn ≥ 1.3 fits with internal cross-fitting) or hashing for open vocabularies.
- Trap: target encoding fit on the full data is label leakage. Decide the unseen-category behavior up front.

## 5. Temporal and as-of features
- Lags, rolling means, counts and time-since-last-event, all computed "as of" the prediction time.
- Default: `groupby(entity)[col].shift(1).rolling(n)` so the window ends before the prediction row.
- Trap: a rolling window that includes the current row or later rows looks clean on raw columns and leaks after engineering. Re-run the leakage scan on the engineered set.
- Sensor and forecast inputs (data delay, known-ahead inputs, sensor health): `skills/forecast/references/features.md`.
- Add calendar features (hour, day of week, month) when seasonality matters.

## 6. Crosses and interactions
- Only with a hypothesis. Trees learn interactions on their own; crosses help mostly linear models.
- Trap: crossing high-cardinality columns multiplies sparsity and serving cost.

## 7. Text and embeddings
- Baseline: `TfidfVectorizer` fit on train. Then pretrained embeddings if the baseline falls short.
- Positional encodings only when order matters and the model doesn't see order.

## 8. Dimensionality reduction
Use only for a reason: very many features, strong collinearity, a latency or memory limit, or sparse text.
- **PCA** for dense numeric data (scale first). **TruncatedSVD** for sparse matrices such as TF-IDF.
- Choose the number of components from cumulative explained variance, or by CV against no reduction.
- **UMAP / t-SNE** are for visualizing structure in EDA, not for model features. They have no reliable `transform` for new rows.
- Put the reducer inside the Pipeline after scaling.
- Trade-off: components are harder to interpret, so feature importance and error analysis get harder. Keep a no-reduction baseline and keep the reduction only if it matches or beats it.

## 9. Feature selection
- **Filter:** drop near-zero-variance and duplicate columns; for highly correlated pairs keep the one that's cheaper to serve; `mutual_info_classif` / `mutual_info_regression` to rank.
- **Wrapper:** `RFECV` for a small candidate set.
- **Embedded:** L1 (`LogisticRegression(l1_ratio=1, solver="saga")`, `Lasso`) or tree importance via `SelectFromModel`.
- Trap: selecting features on the full dataset before CV is leakage. Put the selector in the Pipeline so each fold selects independently.

## 10. Importance and ablation
- Use permutation importance on validation data to see what the model relies on:

```python
from sklearn.inspection import permutation_importance

result = permutation_importance(pipeline, X_val, y_val, n_repeats=10, random_state=42)
```

- Drop-column ablation (retrain without the feature and compare CV) is the final keep / drop test; how to run and read it is in `feature-audit.md`.
- Importance is not causation.

## 11. Generalization and cost
- **Coverage:** share of non-null values, in train and in recent data.
- **Stability:** compare an early and a late training window with `skills/drift-check/scripts/drift_report.py`. A feature that moves a lot within the training period will likely move after launch.
- **Cost:** what each feature costs to compute and fetch at serving time. A feature that's expensive or slow for a small gain should go.
- Raw IDs invite memorization. Drop them unless they are a deliberate entity key.
