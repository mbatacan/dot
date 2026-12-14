# Databricks deployment notes

Load this when the deployment target is Databricks. Details change between releases, so check the current Databricks docs for exact syntax rather than trusting this file for flags and field names.

## Choose the serving mode
- **Batch scoring**: a Databricks Job (notebook or Python wheel task) reading a Delta table and writing predictions to a Delta table. Default choice unless a latency requirement says otherwise.
- **Real-time**: a Model Serving endpoint (serverless, scale-to-zero optional). Use only when callers need sub-second responses. It costs more and has payload and latency limits.
- Streaming inference is a third option (Structured Streaming + the model as a UDF). Only if the data is already streaming.

## Register in Unity Catalog
- Log the model with MLflow, including the preprocessing, as a single `Pipeline` or pyfunc, so serving cannot drift from training. Log a **signature** and an `input_example`.
- Register to a three-level name (`catalog.schema.model`). Promote with **aliases** (`@champion`, `@challenger`), not stages (stages are legacy).
- Consumers load `models:/catalog.schema.model@champion`. Rollback = point the alias at the previous version. No redeploy.

## Package and deploy with Asset Bundles
- Define jobs, endpoints, and pipelines in `databricks.yml` with `dev` and `prod` targets. Deploy with `databricks bundle validate`, then `databricks bundle deploy -t <target>`.
- Keep everything in git. No notebooks edited by hand in the prod workspace.
- Pin library versions in the job's environment/wheel. The cluster runtime version is part of the contract, so pin it.
- Secrets via Databricks secret scopes, referenced from the bundle. Never in the repo.
- CI: run tests and `bundle validate` on every PR, and deploy to `prod` only from the main branch.

## Monitor
- Enable **inference tables** on Model Serving endpoints to capture requests and responses, then feed them to `/drift-check` against the training data.
- For batch jobs, write predictions with a run timestamp and model version column so any score can be traced to the model that produced it.
- Alert on job failure, empty output, and row-count anomalies, not just on exceptions.

## Review checklist additions
- Does the batch job produce the same output when re-run for the same date (idempotent write, e.g. `replaceWhere` or MERGE)?
- Is the model loaded by alias, and is there a documented step for pointing it back?
- Are the dev and prod targets using separate catalogs/schemas so a dev run cannot overwrite prod tables?
- Are cluster size and autoscaling limits set, so a bad run can't spend unbounded budget?
