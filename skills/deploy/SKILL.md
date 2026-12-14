---
name: deploy
description: >-
  Prepare or review a model deployment — packaging, inference contract, batch vs. real-time,
  train/serve skew, drift monitoring, rollback. Usage: /deploy <path-or-description>
---

Deploy or review the deployment of: $ARGUMENTS

No argument: review the deployment config in the repo (`databricks.yml`, serving code, a `Dockerfile`). If there is none, ask what is being deployed.

Examples:
- `/deploy`
- `/deploy src/churn/serving/`
- `/deploy nightly batch scoring of the churn model on Databricks`

## Step 1: Work through the checklist

`references/checklist.md` covers packaging, the inference contract, batch-vs-real-time, train/serve skew, monitoring, and rollback. For a review, check each item against the actual code/config. For a design, make a concrete recommendation on each, not a menu of options.

If the target is Databricks, also work through `references/databricks.md`. If the target is Kubernetes/k3s, hand the cluster side to `/k8s-deploy`.

## Step 2: Train/serve skew is the priority check

Cross-check the serving-time feature computation against the training pipeline from `/feature-engineering`. If serving reimplements feature logic instead of reusing the same `Pipeline`/transform code, flag this as the top risk — it's the most common way a model scores well offline and silently fails in production.

## Step 3: Run the pre-deployment gate

Before calling a deployment ready, run the `deploy-check` agent's checklist (build, type check, tests, env var validation, health check) — this skill covers the ML-specific concerns; `deploy-check` covers the general release-readiness ones. Don't duplicate its checks here.

Before calling it done, check the real artifact, not the job status: `references/verify-artifact.md`.

## Step 4: Report

A findings table (review) or a deployment plan covering packaging, the contract, serving mode, skew mitigation, monitoring, and rollback criteria (design). State what's blocking vs. what's a nice-to-have — don't flatten everything to the same severity.

## Definition of done

1. The packaged model loads in a fresh environment from the registered artifact and predicts on a sample row.
2. Serving imports the training transform code (grep shows no second copy of the feature logic).
3. The input schema in the serving contract matches the training feature list, column for column.
4. Rollback is a named command or alias change, and it was dry-run or read back.
5. Monitoring names the drift check, its schedule, and the retrain trigger.
6. The `deploy-check` agent ran and its verdict is pasted.
7. `references/verify-artifact.md` was followed against the real output table or endpoint.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun, then report one line of pass or fail with its evidence, plus anything not verified.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 6 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
