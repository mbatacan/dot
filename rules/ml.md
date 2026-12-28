---
paths:
  - "**/*.ipynb"
  - "**/ml_spec.md"
  - "**/{models,features,training,evaluation,ml}/**/*.py"
  - "**/*{train,model,feature,eval,predict,score}*.py"
---

# ML Standards

- Split first, before scaling, imputing, or any EDA that informs a decision. Fit imputers, scalers, and encoders on train only, inside a `Pipeline`, and apply those train statistics unchanged to val, test, and serving. Exploring the full data lets test rows shape your choices.
- Time-dependent data gets a time-based split; grouped data (users, patients) gets a group split.
- Lock the test set. Tune on CV or validation. Touch the test set once per candidate model family, not per tweak.
- Baseline first: a dummy model, then a simple one. A complex model must clearly beat both on the metric that matters.
- Pick the metric from the business decision, not by default. Accuracy on imbalanced data is a mismatch. Check calibration if probabilities are used: fit calibrators on held-out data, never the test set, and pick the threshold after calibrating.
- Set and log seeds. Log params, metrics, data version, and the git SHA to MLflow for every run.
- Serving reuses the training transform code. Never reimplement feature logic at inference.
- A metric that looks too good (AUC > 0.99) is a leakage suspect until proven otherwise.
- Significance tests are nonparametric unless normality, equal variance, and independence were checked. Report an effect size and CI with every p-value, and correct for multiple comparisons. Test model gaps with a paired test across folds, not by eyeballing.
- Evaluate on slices, not just the aggregate. Add invariance and directional-expectation tests for anything that ships.
- Batch prediction before online, inline features before a feature store, the simplest infrastructure that meets the requirement.
- Name the retraining trigger and the rollback path before deploying. Roll out via shadow → canary → A/B, not a big bang.
- Monitor predictions and features for drift, and check for upstream pipeline breaks before blaming the world.
- Principles source: Chip Huyen, *Designing Machine Learning Systems* — details in `skills/ml-architect/references/designing-ml-systems.md`.
- Track each project in `docs/ml_spec.md`; run `/ds-flow` to see the stage and the next step.
- Skills: `/ds-flow`, `/ds-ml-planning`, `/model-dev`, `/model-eval`, `/ml-review`, `/drift-check`, `/mlflow-compare`, `/stat-test`.
