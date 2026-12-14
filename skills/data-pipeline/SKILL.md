---
name: data-pipeline
description: >-
  Design or review a data pipeline for idempotency, partitioning, incremental processing,
  late-arriving data, schema contracts, and orchestration retry safety (Spark/Databricks-aware).
  Usage: /data-pipeline <path-or-description>
---

Design or review the data pipeline at/described by: $ARGUMENTS

No argument: review the pipeline code changed on this branch. If none changed, ask whether to review a path or design from a description.

Examples:
- `/data-pipeline`
- `/data-pipeline src/churn/etl/`
- `/data-pipeline daily incremental load of orders into main.sales.orders`

If the argument is a file/glob, read the pipeline code (SQL, Python/Spark jobs, Airflow/Dagster DAGs) before evaluating it. If it's a description of a pipeline to design, treat this as a design task, not a review.

## Step 1: Identify the shape

- Batch or streaming?
- Full-refresh or incremental? What's the high-water mark?
- Orchestrator (Airflow, Dagster, Databricks Jobs, cron)?
- Spark/Databricks involved? (loads the relevant checklist sections below)

## Step 2: Run the checklist

Work through `references/checklist.md` — idempotency, partitioning/incremental processing, schema contracts, orchestration/retries, and the Spark/Databricks-specific sections that apply.

## Step 3: For a review — report findings

For each checklist item that fails or is unclear, state the concrete failure scenario (e.g. "a retried task will double-insert because there's no unique key on the merge"), not just "idempotency: unclear."

## Step 4: For a design — propose the approach

Cover: partition/incremental strategy, idempotency mechanism (merge key, upsert), late-data handling window, schema contract enforcement (point to `/data-quality` for the diff check), and orchestration/retry semantics. State the recommendation, not just the options — this is a design decision, not a survey.

For a pipeline that has run, confirm the written table (row count, grain, idempotent re-run) with `skills/deploy/references/verify-artifact.md`.

## Step 5: Report

A findings table (review) or a short design doc (design), plus any concrete code/config changes if the user asks for implementation, not just the assessment.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 2 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
