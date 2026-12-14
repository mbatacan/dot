# Designing ML Systems — principles to apply

Distilled from Chip Huyen, *Designing Machine Learning Systems* (O'Reilly, 2022). These are my paraphrased takeaways, organized by lifecycle stage, as questions to ask and defaults to apply. They are not quotes and carry no chapter numbers, so check the book for the original argument. Agents and skills cite this file by section number; it is meant to be loaded on demand, not always. Where a checklist or rule already states a point, this file points to it instead of repeating it.

## 0. Framing
- ML is an iterative loop (scope → data → model → deploy → monitor → back to data), not a pipeline you walk once. Plan for the second and third iteration from the start.
- Tie the ML objective to a business objective. A model metric that no one can connect to the business decision is a warning sign. State the business metric the model is supposed to move, and the action the prediction triggers.
- Ask whether ML is needed at all. It earns its cost when the problem is learnable, patterns exist in data, the task is repetitive, the patterns change, and the scale is large. A heuristic or SQL rule is a legitimate answer and is also the baseline.
- Agree on acceptance criteria before building. Requirements: reliability (ML fails silently: the job succeeds while predictions are wrong), scalability, maintainability, adaptability. Ask what happens when the model is wrong, when load spikes, when a new person inherits it, when data shifts.
- Pick the failure mode you can live with. Decide the cost of a false positive vs. a false negative before choosing a threshold.

## 1. Data
- Data quality dominates: fix labels, coverage, and leakage before reaching for a bigger model.
- Sampling: know how the training set was selected. Non-probability samples (convenience, snowball) bias the model. Prefer stratified or reservoir sampling when sub-sampling, and say which.
- Labels: define what the label means and when it matures. Natural labels (clicks, outcomes) lag and are proxies, and "no event yet" is not a confirmed negative, so set a label window. Price hand labels, and consider weak supervision, semi-supervised and transfer learning, and active learning before buying more. Measure label noise and inter-annotator agreement; keep label source and guideline version with each example.
- Class imbalance: choose the metric first (PR-AUC, F1, per-class recall), then resampling or class weights. Resample only the training split, never the evaluation data.
- Leakage is the most common reason a model looks great offline and fails in production. Causes and checks: `skills/ml-review/references/checklist.md` and the lifecycle table in `skills/feature-engineering/references/feature-audit.md`.
- Data iteration over model iteration: augmentation is fine, but only on training data and only transformations that keep the label valid.

## 2. Features
How-to and traps: `skills/feature-engineering/references/` (`techniques.md`, `missing-values.md`, `feature-audit.md`).
- Every feature must be available at prediction time with the same definition and the same freshness. Build rolling features "as of" the prediction time. If it can't be computed online, it can't be a feature for an online model.
- Remove features that are unstable, expensive, or unavailable at serving time. Check coverage and value stability over time and across groups.
- Use inline features unless a shared feature store has a concrete payoff (see `/ml-architect` Step 4).

## 3. Model development and evaluation
- Start simple and build baselines before complexity: a random baseline, a majority-class/zero-rule baseline, a simple heuristic, a simple model, the existing solution, and human performance if relevant. Everything is compared against these.
- Avoid the state-of-the-art trap: a published model that wins a benchmark may not fit your data, latency, or maintenance budget.
- Compare candidates fairly: same split, same metric, comparable tuning budget, variation across seeds, not a single lucky run. Look at learning curves before assuming more data or a bigger model helps. Overfitting a tiny batch is a cheap check that the pipeline works.
- Offline evaluation beyond one aggregate number (slices, invariance and directional tests, calibration: `rules/ml.md` and `skills/model-eval/references/`). Also:
  - **Perturbation tests**: small noise on inputs should not flip outputs, because production inputs are noisier than the lab's.
  - **Slice sizes**: enough rows per slice to trust it. An aggregate hides failures (Simpson's paradox is real here).
  - **Low confidence**: define what the system does on low-confidence predictions (abstain, escalate, fall back).
- Ensembles buy accuracy at the cost of latency and complexity. Justify them against the baseline.

## 4. Deployment
- Batch vs. online prediction: batch is simpler, cheaper, and sufficient far more often than assumed. Online prediction needs a latency budget (measure p95/p99, not the average, across the whole path including feature retrieval), a feature path available at request time, and a fallback.
- Train/serve skew is the top deployment risk. Batch and streaming versions of a feature must agree point-in-time. Checks: `skills/deploy/references/checklist.md`.
- Compress or optimize (quantization, distillation, pruning, batching) only when a measured latency or cost target requires it, and re-check quality and calibration on the target hardware.
- Edge vs. cloud is a data-privacy, latency, and cost decision. State which constraint drives it.
- Deployment is not the finish line. Most of the cost of an ML system is paid after launch. Plan the on-call story, rollback, and ownership before shipping.

## 5. Monitoring and drift
- Monitor operational metrics (latency, throughput, errors, resource use) and ML-specific ones. For ML, in order of how directly they reflect quality: accuracy-type metrics when labels arrive (and with what delay), then predictions (distribution, share per class), then features, then raw inputs.
- Know the kinds of shift: covariate shift (input distribution changes), label shift (output distribution changes), and concept drift (the input-to-label relationship changes). Detect with distribution tests, not just by eye (see `/drift-check`), and remember that drift in a feature is a symptom to investigate, not by itself proof the model got worse. Pick comparison windows that respect seasonality.
- Many "drift" alerts are upstream pipeline breaks (schema change, unit change, null spike) or a model/feature version change. Check for those first.
- Beware degenerate feedback loops: when the model's output influences the data it is later trained on (recommendations, rankings, approvals), popular items get more popular and errors reinforce themselves. Log exposure, and add exploration, randomization, or holdouts.

## 6. Continual learning and testing in production
Promotion gate, rollback, and the model card are checks in `skills/deploy/references/checklist.md`.
- Retrain on a schedule with fresh data before building anything stateful. Move to stateful/incremental training only when the retraining cost or freshness need justifies it. Stages: manual stateless → automated stateless → automated stateful → triggered continual learning.
- Choose the cadence with a time-ordered backtest: train on different historical windows, score on the same later period, and weigh the gain against compute, label delay, and release risk. Compare data iteration (fresher data) with model iteration (new features or architecture) and do the cheaper one that pays more.
- Before full rollout, test in production in increasing order of risk: shadow deployment (new model runs, output logged, not served), then canary release (small traffic share), then A/B test for causal impact, with bandits where regret matters.
- Evaluate a new model against the current one on live traffic, using the business metric, with enough sample size and a pre-declared success criterion.

## 7. Infrastructure and people
- Pick the simplest infrastructure that meets the scale. Do not adopt orchestration, a feature store, or Kubernetes just because they are standard at big companies.
- Separate environments: dev, staging, and production, with configuration in version control.
- Reproducible environments (locked dependencies, container images) and versioned data/models. A model store keeps more than the binary: code and data references, feature and preprocessing versions, evaluation artifacts, owner.
- User experience: consistency, handling of wrong predictions, and smooth failure are part of the model's quality.
- Responsible AI: check slice performance across protected or sensitive groups when the application affects people. Some uses should not be built.
