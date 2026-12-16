# DS project flow: stages, skills, and tracks

The spec template (`spec-template.md`) holds the exit checkpoints for each stage. This file says what to run and when to loop back. Where each stage's code lives: `project-layout.md`.

## 1. Frame
- **Goal:** a defensible problem statement before any data work.
- **Run:** `/ds-ml-planning <problem>` (creates the spec); `ml-planner` agent for a read-only draft.
- **Hand forward:** metric and threshold, label definition, split strategy, baseline to beat.
- **Loop back here when:** the metric turns out to be the wrong proxy, or label definition changes.

## 2. Data
- **Goal:** trustworthy tables, labels, and a locked split.
- **Run, in order:** `/data-pipeline` (if building or reviewing a pipeline) → `/data-quality <path> key=<col>` (grain, keys, nulls; no modeling choices) → **fix the split and lock the test set** → then on the train split only: `/eda <path> target=<col>` → `/stat-test distribution <path> --cols ...` (shape and normality, which sets the test family for later steps) → `/stat-test correlate <path> --cols ... --target <col>` → `/data-clean <path>` → `/sql-review` for SQL-built datasets.
- **Hand forward:** a clean, versioned dataset and the split definition.
- **Gate:** locking the test set is the user's call; after that nothing reads it.
- **Loop back here when:** a leakage finding traces to the data, label noise is higher than assumed, or a pipeline break is found by `/drift-check`.

## 3. Features
- **Goal:** model inputs that are available at prediction time, stable, and worth their cost.
- **Run:** `/feature-engineering <path> target=<col>`: spec → transforms → optional reduce/select → verify. Use `/eda` for distributions, `/stat-test correlate` for feature-feature redundancy and feature-target association, and `/drift-check` (early vs. late training window) for stability. The feature audit in `/feature-engineering` adds correlation plots, solo and permutation importance, and a combination-leakage check on the training split; ablation is run and reviewed once. Details are in `skills/feature-engineering/references/` (`techniques.md`, `feature-audit.md`, `missing-values.md`).
- **Hand forward:** a fitted-on-train Pipeline, the feature table, and any reduction decision.
- **Loop back here when:** `/ml-review` finds leakage or train/serve skew, an ablation shows a feature isn't earning its cost, or a metric looks too good.

## 4. Model
- **Goal:** the simplest model that clearly beats the baselines.
- **Run:** `/model-dev` → `/train <script>` → `/mlflow-compare <experiment> metric=<name>` → `/stat-test models <fold_scores.csv>` before calling a winner over the baseline. For a sustained improvement run, follow `skills/model-dev/references/hillclimb.md` and keep `references/decision-log.md`.
- **Hand forward:** the chosen run, as a link with a readable label, and its CV score.
- **Gate:** the test set is read once per model family, with the user's go-ahead. Hillclimb attempts on the frozen split run unattended.
- **Loop back to 3 when:** a complex model barely beats the simple baseline (the features or framing are the problem, not the model).

## 5. Evaluate
- **Goal:** evidence the model is good enough, in the places that matter.
- **Run:** `/model-eval <predictions> slice=<col>` → `/stat-test groups --value <error> --group <slice>` (are slice differences real, with effect sizes) → calibration check on `y_prob` (calibrate on validation or CV if probabilities are consumed, then pick the threshold) → `/model-test <module>` → `/ml-review <path>` (or `ml-reviewer` agent) → `/explain-model` when people outside the team will use or question the model → `/ds-tech-review` when conclusions go into a report.
- **Hand forward:** test score, threshold, slice results, review verdict.
- **Loop back when:** a slice fails (3 or 2), the review finds leakage (3), or the metric doesn't match the decision (1).

## 6. Deploy
- **Goal:** a rollout that can be reversed.
- **Run:** `/ml-architect <description>` (system design into the spec) → `/deploy` (Databricks or general) or `/k8s-deploy` (k3s) → `mlops-engineer` agent for config review → `deploy-check` agent before release.
- **Hand forward:** deployed version, rollout and rollback plan, model card.
- **Gate:** deploys and alias changes need the user's approval.
- **Loop back to 4 when:** serving latency or cost misses the budget and a smaller model is the fix.

## 7. Operate
- **Goal:** catch silent failure and decide when to update.
- **Run:** `/drift-check <reference> <current>`; `/model-eval` on the recent window once labels mature (metrics and calibration decay); `experiment-analyst` agent to decide between retraining, investigating upstream, or doing nothing.
- **Hand forward:** a logged decision per check.
- **Gate:** retrain and promote are the user's decision; the checks themselves run unattended.
- **Loop back when:**
  - upstream data broke → 2
  - labels matured and the model degraded → 4 (retrain) or 3 (features)
  - labels matured and only calibration drifted (ranking stable) → refit the calibrator (4)
  - the business question changed → 1

## Tracks by project type

| Type | Stages | Substitutions |
|---|---|---|
| Supervised tabular (classification/regression) | 1–7 | none |
| Forecasting, sensor data | 1–7 | `/forecast` covers gaps, inputs, models, and ranges across stages 2 to 5; Evaluate is a test from several past dates against last-value and same-as-last-season forecasts |
| Ranking / recommendation | 1–7 | Evaluate uses NDCG/MRR and a feedback-loop check; Operate adds exposure logging and interleaving / A/B |
| Unsupervised (clustering, anomaly detection) | 1–7 | No label window; Evaluate uses stability across seeds and windows, domain review of samples, and precision on a small labeled audit set if one exists |
| Deep learning on unstructured data | 1–7 | Features shrink to preprocessing and augmentation; Model starts from a pretrained baseline; sklearn-specific checks become `N/A — <reason>` |
| Analysis / experiment readout (no model shipped) | 1, 2, then Analyze and Communicate | `/experiment` first when the data does not exist yet or the claim is about cause; analyze with `/eda`, `/stat-test groups|anova|correlate|distribution`, and `/ds-tech-review`; stages 3–7 are `N/A` |
| Research / notebook deliverable | 1–5 | Stages 6–7 are `N/A`; run `/clean notebook` before sharing |

A checkpoint that doesn't apply is marked `N/A — <reason>`, never left blank. LLM/GenAI application evals need a different playbook and are not covered here.
