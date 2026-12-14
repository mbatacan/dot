---
name: feature-engineering
description: >-
  Build a feature spec and an sklearn Pipeline/ColumnTransformer fit on train only, with an
  automated leakage scan against the target, plus optional dimensionality reduction and feature
  selection. Usage: /feature-engineering <path> target=<column>
---

Engineer features for: $ARGUMENTS

No argument: use the training split and target named in `docs/ml_spec.md`. If the target is not stated anywhere, ask for it.

Examples:
- `/feature-engineering`
- `/feature-engineering data/train.parquet target=churned`

Parse the arguments: the first token is the file path; `target=<col>` is required.

Technique details (missing values, encoding, temporal features, PCA/SVD, selection, importance) are in `references/techniques.md`; load the sections you need rather than reading it all. Missing-value options and checks are in `references/missing-values.md`; the feature audit and lifecycle-leakage guide is `references/feature-audit.md`.

## Step 1: Leakage check

On the training split only, look for:
- a feature with |correlation| of 0.95 or more with the target, or an exact copy of it;
- a name that suggests future information (`_after`, `_post`, `next_`, `resolved`, `paid`);
- exact duplicate rows, or the same entity on both sides of the split.

Investigate every hit before keeping the feature. A real signal and a leak look identical in a correlation table; only knowing when the field is written tells them apart. The lifecycle table in `references/feature-audit.md` lists where leakage gets in.

## Step 1b: Feature audit

On the training split only, in a scratch script or notebook (nothing is changed in the data):
1. Plot the feature correlation matrix and the correlation of each feature with the target. Say what each plot shows.
2. Score each feature alone on a holdout (time- or group-based when rows are not independent). A single feature at 0.95 or better is a suspect.
3. Fit a baseline model (HistGradientBoosting is a fine default) and compute permutation importance on the holdout.
4. If the full model scores very high and no single feature explains it, look for combination leakage (`references/feature-audit.md`).
5. For a feature you plan to drop, remove it and refit with cross-validation, one at a time. Near-duplicates cover for each other, so a change inside the fold spread is "no measurable effect", not "safe to drop".

On a wide table (hundreds of features), filter to the top 30 or so by solo score or importance first; per-feature fits are the cost.

State the defaults you used (model, split, seed) and what you did not check: joins, time windows, target-derived aggregates, serving availability, stability.

## Step 2: Build the feature spec

Write a table (in the report, not necessarily a file) of every candidate feature:

| Feature | Source column(s) | Available at prediction time | Missing handling | Encoding / transform | Serving cost | Leakage risk |
|---|---|---|---|---|---|---|
| `age_bucket` | `age` | yes | median + indicator | `pd.cut` into 5 bins | none | none |

A feature that isn't available at prediction time with the same definition and freshness can't be used.

## Step 3: Choose transforms

Pick the missing-value, scaling, encoding, temporal and text handling per column using `references/techniques.md` §1–7.

## Step 4: Reduce or select (only when justified)

Only if there are very many features, strong collinearity, a latency or memory limit, or sparse text. Use §8–9 of `references/techniques.md`, put the reducer or selector inside the Pipeline, and compare against no reduction by CV. Keep the reduction only if it matches or beats the baseline.

## Step 5: Implement as a Pipeline

Build transforms as an sklearn `Pipeline` / `ColumnTransformer`, not manual DataFrame mutation, so training and serving use identical logic and nothing is fit on data it shouldn't see:

```python
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer

preprocess = ColumnTransformer([
    ("num", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), numeric_cols),
    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_cols),
])
```

**Fit only on the training split** (`preprocess.fit(X_train)`, then `.transform()` on val/test) — never `fit_transform` on the full dataset before splitting. If cross-validating, put `preprocess` (and any reducer or selector) inside the CV `Pipeline` so each fold fits it independently.

## Step 6: Verify

- Re-run the leakage check against the *engineered* feature set (transform the full data through the fitted pipeline, then check that) to confirm no new leakage was introduced by the transforms themselves (e.g. a rolling window computed without a shift, which would look clean on raw columns but leak once engineered).
- Stability: run `skills/drift-check/scripts/drift_report.py` on an early vs. a late training window (see `/drift-check`). Flag features that move a lot.
- For any feature you plan to drop, confirm with permutation importance or a one-at-a-time refit (`references/feature-audit.md`). Drop one at a time; near-duplicates cover for each other.

## Step 7: Report

The feature spec table, the leakage check results (before and after), stability flags, the reduction or selection decision with its CV evidence, and where the Pipeline code now lives. If the project has `docs/ml_spec.md`, record these in its section 3 (see `/ds-flow`).

## Definition of done

1. Every feature in the spec table has a filled "available at prediction time" cell.
2. The leakage check output (before and after transforms) is pasted, with no feature at |corr| 0.95 or more unexplained.
3. The Pipeline `fit` is called on the train split only (grep for `fit_transform` on the full frame).
4. Reducers and selectors sit inside the CV Pipeline, not before it.
5. A feature dropped in the report has a one-at-a-time refit or permutation importance result next to it.
6. The drift report for early vs. late training windows is attached, and moving features are listed.
7. The Pipeline code path is named, and it is the same object serving will load.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun, then report one line of pass or fail with its evidence, plus anything not verified.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 3 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
