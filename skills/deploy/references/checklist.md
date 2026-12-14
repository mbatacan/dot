# Model Deployment Checklist

## Packaging
- [ ] Model artifact + preprocessing pipeline are packaged together (a `Pipeline`, not a bare model with separate manual preprocessing that can drift out of sync)
- [ ] Dependencies pinned (exact versions, not ranges) for the serving environment
- [ ] Model version is tracked and traceable back to the training run that produced it (MLflow run ID, git SHA)

## Inference contract
- [ ] Input schema documented: column names, types, nullability, valid ranges
- [ ] Output schema documented: what's returned, in what format, what a missing/error case looks like
- [ ] Contract is enforced (validated at the API boundary), not just documented

## Batch vs. real-time
- [ ] Latency requirement stated — if <100ms, real-time serving; if it's a daily/hourly decision, batch is simpler and cheaper
- [ ] For real-time: cold-start behavior, autoscaling, timeout handling, and p95/p99 latency measured across the whole path (feature retrieval included), not the average
- [ ] Any fallback (simpler model, heuristic, cache) is observable and labeled, never silently passed off as the primary model
- [ ] For batch: what triggers the run, what happens on partial failure

## Train/serve skew
- [ ] Serving-time feature computation uses the *same* code path as training (the `Pipeline` from `/feature-engineering`, not a reimplementation)
- [ ] Any feature that depends on "as of now" data (rolling windows, joins) is computed identically at train and serve time — this is the single most common source of a model that scores well offline and fails online

## Monitoring
- [ ] Prediction distribution monitored for drift against the training distribution
- [ ] Input feature distributions monitored for drift (upstream schema/behavior changes)
- [ ] Ground truth (when it arrives) is logged so realized performance can be measured, not just predicted-vs-training comparisons

## Observability
- [ ] Each prediction is logged with a timestamp and the model and feature versions
- [ ] Every alert has an owner and a next step

## Test in production
- [ ] Rollout path chosen: shadow → canary → A/B, riskiest last
- [ ] Success metric and guardrails declared before exposure
- [ ] Promotion is a gate separate from training; a challenger doesn't replace the champion automatically

## Model card
- [ ] Intended use and out-of-scope uses
- [ ] Evaluation data and slices, decision threshold, known limitations
- [ ] Owner and model version

## Rollback
- [ ] Previous model version stays deployable (not deleted on deploy)
- [ ] Rollback trigger criteria defined ahead of time (metric threshold, error rate) — not decided ad hoc during an incident
