---
name: ml-architect
description: >-
  Design an ML system's architecture — data flow, feature store vs. inline features,
  orchestration, storage layout, retraining cadence/triggers, cost/latency budget. Writes the
  deploy and operate sections of the project spec (docs/ml_spec.md), not code. Usage:
  /ml-architect <description>
---

Design the ML system architecture for: $ARGUMENTS

No argument: design for the project in `docs/ml_spec.md`, else the system under discussion. Ask only the Step 1 questions those do not answer.

Examples:
- `/ml-architect`
- `/ml-architect daily churn scores for 2M customers, read by the CRM`

This produces a design document, not an implementation — for building the actual pipeline/model/deployment, use `/data-pipeline`, `/model-dev`, and `/deploy` once the architecture is settled.

Ground the design in `references/designing-ml-systems.md` (principles distilled from Chip Huyen's *Designing Machine Learning Systems*): start simple, batch before online, inline features before a feature store, a named retraining trigger, and a rollout path of shadow → canary → A/B. Flag any proposal that departs from these and say why.

## Step 1: Establish constraints before proposing anything

Ask (don't assume) if not already stated:
- Latency budget: real-time (<100ms), near-real-time (seconds), or batch (hours/daily)?
- Data volume and growth rate
- Team's existing stack (Databricks? Airflow? A feature store already in use? Don't propose a new one if an equivalent already exists)
- Retraining cadence expectation: continuous, scheduled, or triggered by drift?

## Step 2: Acceptance criteria

State what "good enough to run in production" means before designing: the business metric the model moves, the model metric and threshold that stands in for it, and a target for each of reliability (what a silent failure looks like and what catches it), scalability, maintainability (who owns it), and adaptability (how a data shift gets handled). The experiment-level plan (split, baselines, leakage) belongs to `/ds-ml-planning`, not here.

## Step 3: Propose the data flow

Source → transformation → feature storage → training → serving → monitoring, as a concrete diagram (ASCII is fine), not a list of buzzwords. Name the actual technology at each stage given the constraints from Step 1.

## Step 4: Feature store vs. inline features

Default to **inline features** (computed in the training/serving pipeline directly) unless there's a concrete reason for a feature store: multiple models sharing features, a hard requirement for train/serve consistency across teams, or feature reuse that's already causing duplication. A feature store is infrastructure overhead — don't recommend one speculatively.

## Step 5: Retraining cadence and triggers

State a concrete policy: scheduled (e.g. weekly) and/or triggered (e.g. drift metric crosses a threshold, or a minimum amount of new labeled data has accumulated). "Retrain when needed" is not a policy — name the trigger.

Set the cadence from evidence: a time-ordered backtest comparing models trained on different historical windows against the same later period, weighed against compute and label delay. Target automated stateless retraining; move to stateful training only if cost or freshness requires it, and say which.

## Step 6: Monitoring and rollout

- **Monitoring:** operational metrics, plus ML metrics in order of directness (realized accuracy once labels mature, prediction distribution, features, raw inputs). State the label delay, and name an owner and next step for each alert.
- **Rollout and rollback:** shadow → canary → A/B, with the success metric and guardrails declared up front. Promotion is a gate separate from training. The previous model stays deployable.

## Step 7: Cost/latency budget

Estimate order-of-magnitude cost and latency for the proposed design at the stated data volume. Flag any component that's clearly over-engineered for the actual scale (e.g. a distributed feature store for a dataset that fits in memory).

## Step 8: Write the design doc

Write the design into the project's end-to-end spec, `docs/ml_spec.md`, using `skills/ds-flow/references/spec-template.md`. If the spec doesn't exist, create it from the template and leave sections 1-5 as pending (point to `/ds-ml-planning`).

- Section 1 (Frame): acceptance criteria from Step 2, if empty.
- Section 6 (Deploy): constraints, data flow, serving mode, feature strategy, rollout and rollback, and the cost/latency estimate.
- Section 7 (Operate): monitoring, alert owners, and the retraining trigger with the backtest behind it.
- Add open questions that need a decision before implementation to the spec's open-questions list, and record judgment calls in the decisions log.

## Step 9: Report

Present the updated spec sections and point to `/ds-flow` for the next step. Flag anywhere you made a judgment call the user might want to weigh in on (e.g. picking inline features over a feature store) rather than presenting it as the only option.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 6 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
