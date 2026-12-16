---
name: ds-ml-planning
description: >-
  Produce a structured DS/ML experiment plan — problem framing, split strategy, leakage risks,
  baseline, model candidates, eval metrics, and MLflow tracking setup. Writes the end-to-end
  project spec (docs/ml_spec.md). Usage: /ds-ml-planning <problem description>
---

Produce a structured experiment plan for: $ARGUMENTS

No argument: plan for the problem described in the conversation or the README. State it in one sentence and confirm it before Step 1.

Examples:
- `/ds-ml-planning`
- `/ds-ml-planning predict which customers cancel in the next 30 days`

Read any existing project files (notebooks, `README.md`, data dictionaries, config files) before responding. Use what you find — do not hallucinate schema or business context.

## Step 1: Problem framing

Identify or ask the user to clarify:
- **Task type**: binary classification / multiclass / regression / ranking / time-series forecasting / unsupervised / other
- **Target definition**: exact column name and what a positive label or high value means in business terms
- **Success criterion**: the one metric that would constitute "this model is good enough to ship" and who owns that threshold
- **Prediction horizon**: is this batch (daily/weekly) or real-time? Does ordering matter?
- **Is ML needed?** Name the non-ML rule or SQL heuristic the model has to beat, and the action the prediction triggers.
- **Label definition**: what the label means, when it matures (the label window), and whether "no event yet" is a confirmed negative.
- **Error costs**: the cost of a false positive vs. a false negative, since that sets the threshold.

If any of these are ambiguous, stop and ask before proceeding. For a production system design (data flow, retraining, monitoring, rollout), use `/ml-architect` after this plan is settled.

## Step 2: Data inventory

For each data source mentioned or found:

| Source | Format | Approx rows | Grain | Known issues |
|--------|--------|-------------|-------|--------------|
| ...    | ...    | ...         | ...   | ...          |

Flag immediately:
- Sources that require a join — state the join key and whether it is 1:1, 1:many, or many:many
- Any label that comes from a downstream event (e.g., churn_date after a cutoff) — note the label generation lag
- Sources only available at training time but not inference time

## Step 3: Split strategy

State the recommended split and why. Start from how a new row will arrive in real use; `references/validation.md` has the choices, the harder cases, and how to check the split matches:

- **Random split**: only if data is i.i.d. and no temporal leakage risk
- **Temporal split**: required for any time-based prediction; specify the cutoff dates for train / val / test
- **Group split**: required if multiple rows per entity (patient, customer, session) — split on entity, not row
- **Stratification**: required for classification if minority class < 20%

Recommended sizes: 70 / 15 / 15 unless dataset is small (<5k rows) or large (>1M rows) — explain deviation.

Test set is locked after this step. State that explicitly.

## Step 4: Leakage risk checklist

For each feature column (or feature group if schema is large), flag:

- [ ] **Future information**: does this column encode anything that happens after the prediction cutoff?
- [ ] **Target proxy**: is this column a different encoding of the label (e.g., `cancel_date` alongside `churned`)?
- [ ] **Post-join leakage**: does a join bring in columns computed using the target?
- [ ] **Preprocessing leakage**: will a scaler/encoder be fit on the full dataset before splitting?
- [ ] **ID columns**: uniquely identify rows — should be dropped before training, not used as features

For each flagged column: state the risk and the fix (drop, recompute with cutoff, delay join, etc.).

## Step 5: Baseline plan

Define what the model must beat before adding complexity:

1. **Heuristic baseline**: rule-based prediction (majority class, median value, most recent value for TS)
2. **Simple model baseline**: logistic regression or decision tree with default hyperparameters and no feature engineering
3. **Prior model baseline** (if exists): note the reported metric and the date it was evaluated

Do not proceed to complex models until both baselines are documented.

## Step 6: Model candidates

Recommend 2–3 candidate models given task type, dataset size, and interpretability requirements:

| Model | Why | Interpretability | Notes |
|-------|-----|-----------------|-------|
| ...   | ... | ...             | ...   |

Stack defaults by task:
- Tabular classification/regression (≤1M rows): XGBoost or LightGBM first; logistic regression as baseline
- Tabular with >1M rows or Spark context: LightGBM with early stopping; consider Spark MLlib
- Deep learning: PyTorch/Lightning only if tabular approaches underperform or input is unstructured
- Time series: last value and same-as-last-season as baselines, then up the list in `skills/forecast/references/models.md`

## Step 7: Evaluation plan

State the primary metric and at minimum one secondary metric:

| Task | Primary | Secondary |
|------|---------|-----------|
| Binary classification (balanced) | ROC-AUC | F1 |
| Binary classification (imbalanced) | PR-AUC | F1 at operating threshold |
| Multiclass | Macro F1 | Per-class F1 |
| Regression | RMSE | MAE (robustness to outliers) |
| Ranking | NDCG@K | MRR |
| Time series | MAE, or MASE / RMSSE across series of different sizes | WAPE; how often the range holds. Not MAPE when actuals get near zero |

Also state:
- Whether to use cross-validation or a single val split (and why)
- How the final model will be evaluated (on the locked test set, once, after all tuning is done)
- Any fairness / subgroup metrics needed
- The decision threshold: chosen on validation from the false-positive/false-negative costs, never on the test set

## Step 8: MLflow experiment setup

```python
import mlflow

mlflow.set_experiment("<project>/<task_name>")

with mlflow.start_run(tags={"env": "dev", "git_sha": "<sha>"}):
    mlflow.log_params({
        "model": "<model_name>",
        "features": "<feature_version>",
        "train_cutoff": "<date>",
        "val_cutoff": "<date>",
        "seed": 42,
    })
    # ... train ...
    mlflow.log_metrics({"val_auc": val_auc, "val_f1": val_f1})
    mlflow.sklearn.log_model(pipeline, "model", input_example=X_val.head(3))
```

Name runs as `<model>_<feature_version>_<date>` for sortability.

## Output

Write the plan into the project's end-to-end spec, `docs/ml_spec.md`, using `skills/ds-flow/references/spec-template.md` (create `docs/` if needed; print the spec instead if the user doesn't want files written). If `docs/ml_spec.md` already exists, update it rather than overwrite. If an older `docs/experiment_plan.md` exists, read it in as input.

Fill the spec's sections from the steps above:

- Header: project name, project type (see `skills/ds-flow/references/stages.md`), owner, date.
- Section 1 (Frame): Step 1, plus acceptance criteria and the success metric from Step 7.
- Section 2 (Data): Steps 2 and 3 (sources, joins, split and cutoffs, locked test set).
- Section 3 (Features): the leakage risks from Step 4.
- Section 4 (Model): baselines and model candidates from Steps 5 and 6, and the MLflow setup from Step 8.
- Section 5 (Evaluate): the evaluation plan from Step 7.
- Sections 6 and 7: leave as "pending `/ml-architect`".
- Tick checkpoint items only where this planning step produced the evidence, and mark the stage tracker for stage 1.

List open questions explicitly in the spec. Do not fabricate answers to things that require the user's domain knowledge. End by pointing to `/ds-flow` for the next step.

## Definition of done

1. `docs/ml_spec.md` exists and sections 1 to 5 have no placeholder text left (grep for `TODO` and `<`).
2. The target column name appears in the data file's header (checked by reading the header).
3. Split cutoffs or group key are written as concrete values, and the test set is stated as locked.
4. Every join in the data table names its key and its cardinality (1:1, 1:many, many:many).
5. Each flagged leakage column has a fix written next to it.
6. Both baselines (heuristic and simple model) are named with the metric they will be scored on.
7. The primary metric and the threshold's source (validation, cost-based) are stated.
8. Open questions are listed as questions, with no invented answers.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun, then report one line of pass or fail with its evidence, plus anything not verified.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 1 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
