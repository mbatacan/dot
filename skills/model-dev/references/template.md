# Baseline-first model development template

## 1. Dummy/trivial baseline first

```python
from sklearn.dummy import DummyClassifier  # or DummyRegressor

baseline = DummyClassifier(strategy="most_frequent")  # or "stratified", "mean" for regression
baseline.fit(X_train, y_train)
baseline_score = baseline.score(X_val, y_val)
```

Every subsequent model must beat this. If it doesn't, something is wrong with the features or the framing, not the model choice.

## 2. Simple linear/tree baseline second

```python
from sklearn.linear_model import LogisticRegression  # or Ridge/Lasso for regression
```

This tells you whether the problem needs a complex model at all.

## 3. Pipeline-wrapped CV (leakage-safe)

```python
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import Pipeline

pipeline = Pipeline([("preprocess", preprocess), ("model", model)])
scores = cross_val_score(pipeline, X_train, y_train, cv=5, scoring="roc_auc")
```

Preprocessing goes inside the `Pipeline`, not applied before `cross_val_score` — otherwise every fold's validation fold has already seen train-fold statistics (a leakage source that's easy to miss because it doesn't look like a bug).

## 4. Hyperparameter search against a locked test set

```python
from sklearn.model_selection import GridSearchCV  # or RandomizedSearchCV / Optuna

search = GridSearchCV(pipeline, param_grid, cv=5, scoring="roc_auc")
search.fit(X_train, y_train)
# Test set touched exactly once, after search is done:
final_score = search.best_estimator_.score(X_test, y_test)
```

If tuning against the test set more than once, it stops being a test set — track how many times it's been touched.

## 5. MLflow run logging

```python
import mlflow

with mlflow.start_run():
    mlflow.log_params(search.best_params_)
    mlflow.log_metric("cv_score", search.best_score_)
    mlflow.log_metric("test_score", final_score)
    mlflow.sklearn.log_model(search.best_estimator_, "model")
```
