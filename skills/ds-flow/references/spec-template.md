# ML Spec: <project name>

**Project type:** <supervised tabular | forecasting | ranking | unsupervised | deep learning | analysis | research> (see `stages.md` for the tracks)
**Owner:** <name>
**Current stage:** <1-7>
**Last updated:** <date>

Mark a checkpoint `- [x]` only with evidence (a file, linked run, or report). Mark one that doesn't apply `- [x] N/A — <reason>`. An unexplained blank is open.

## Stage tracker

| # | Stage | Status | Evidence |
|---|-------|--------|----------|
| 1 | Frame | not started | |
| 2 | Data | not started | |
| 3 | Features | not started | |
| 4 | Model | not started | |
| 5 | Evaluate | not started | |
| 6 | Deploy | not started | |
| 7 | Operate | not started | |

Status is `not started`, `in progress`, or `done`.

## 1. Frame

- **Decision and action:** <what the prediction changes, and who acts on it>
- **Business metric:** <what should move>
- **ML task and target:** <task type, target column, positive label meaning>
- **Success metric and threshold:** <metric, value, who owns the threshold>
- **Non-ML baseline to beat:** <rule, SQL heuristic, or existing solution>
- **Label definition:** <what it means, when it matures (label window), is "no event yet" a negative?>
- **Error costs:** <false positive vs. false negative>
- **Acceptance criteria:** <reliability, scalability, maintainability, adaptability targets>

Checkpoint:
- [ ] Decision, action, and business metric stated
- [ ] Success metric and threshold set, with an owner
- [ ] Label definition and window written down
- [ ] FP/FN costs stated
- [ ] Non-ML baseline named

## 2. Data

| Source | Format | Approx rows | Grain | Known issues |
|--------|--------|-------------|-------|--------------|

- **Joins:** <key, cardinality (1:1, 1:many, many:many)>
- **Split:** <random | temporal | group>, cutoffs <dates>, sizes <train/val/test>
- **Test set:** locked on <date>

Checkpoint:
- [ ] Grain and join keys verified unique where expected (`/data-quality`)
- [ ] Label quality checked (noise, lag, coverage)
- [ ] Class balance known; metric chosen for it
- [ ] Split strategy fixed with cutoffs; test set locked, before EDA and cleaning
- [ ] EDA, statistics, and cleaning thresholds computed on train only
- [ ] Distributions and normality checked; test family chosen from them (`/stat-test distribution`)

## 3. Features

| Feature | Source | Available at prediction time | Missing handling | Encoding / transform | Serving cost | Leakage risk |
|---------|--------|------------------------------|------------------|----------------------|--------------|--------------|

- **Reduction / selection:** <none | PCA | SVD | filter | RFECV | L1>, justified by <CV comparison against no reduction>
- **Pipeline code:** <path>

Checkpoint:
- [ ] Every feature has a stated missing / encoding / scaling choice
- [ ] Every feature is available at prediction time
- [ ] Leakage scan clean before and after the transforms
- [ ] Reduction / selection is fit inside the CV Pipeline and justified by an ablation
- [ ] Features are stable across early vs. late training windows
- [ ] Feature audit reviewed (solo power, importance, combination check) and lifecycle leakage table walked through; ablation run once if the set is large

## 4. Model

| Run | Model | Features | CV score | Notes |
|-----|-------|----------|----------|-------|

- **Baselines:** dummy <score>, simple <score>
- **MLflow experiment:** <name>

Checkpoint:
- [ ] Dummy and simple baselines logged
- [ ] Candidates compared on the same split with a comparable tuning budget
- [ ] Runs reproducible: seed, git SHA, data version logged
- [ ] No suspicious run left unexplained (`/mlflow-compare`)
- [ ] Winner beats the baseline under a paired test across folds, with effect size (`/stat-test models`)

## 5. Evaluate

- **Final model run:** [<what the run was>](<run link>)
- **Test score (touched once):** <value>
- **Calibration:** <ECE / Brier skill, method, fit on what>, or "ranking only"
- **Operating threshold:** <value>, chosen on validation (after calibration) from <cost reasoning>
- **Slices checked:** <list, with n per slice>

Checkpoint:
- [ ] Beats the baselines on the metric that matters
- [ ] Slices checked; weak slices noted
- [ ] Slice differences tested, with effect sizes and multiple-test correction (`/stat-test groups`)
- [ ] Probabilities calibrated on held-out data and re-checked, or noted as ranking-only (`/model-eval`)
- [ ] Threshold chosen on validation after calibration, not test
- [ ] Test set touched once
- [ ] Invariance / directional tests pass (`/model-test`)
- [ ] Review verdict is not "do not trust" (`/ml-review`)

## 6. Deploy

**System design**
- **Constraints:** <latency, volume, stack, retraining expectation>
- **Data flow:** <diagram>
- **Serving mode:** <batch | online | hybrid>
- **Feature strategy:** <inline | feature store>, because <reason>
- **Rollout and rollback:** <shadow → canary → A/B, guardrails, promotion gate, rollback>
- **Cost and latency estimate:** <order of magnitude>

**Model card:** intended use <...>, out of scope <...>, evaluation slices <...>, threshold <...>, owner <...>, version <...>

Checkpoint:
- [ ] Acceptance criteria from section 1 met
- [ ] Training and serving use the same transform code
- [ ] Rollout path, success metric, and guardrails declared
- [ ] Previous model stays deployable; rollback trigger defined
- [ ] Model card written
- [ ] Deploy checklist passed (`/deploy`)

## 7. Operate

- **Monitoring:** <operational + ML metrics, label delay>
- **Alert owners:** <alert → owner → next step>
- **Retraining trigger:** <schedule and/or metric threshold>, backed by <backtest>

Drift check log:

| Date | Window | Finding | Action |
|------|--------|---------|--------|

Checkpoint:
- [ ] Monitoring live for predictions and features
- [ ] Every alert has an owner and a next step
- [ ] Retraining trigger named
- [ ] Calibration re-checked when labels mature (`/model-eval`)
- [ ] Loop-back decision recorded after each drift check or retrain

## Decisions log

| Date | Decision | Why |
|------|----------|-----|

## Open questions

1.
