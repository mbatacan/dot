# Data Pipeline Design & Review Checklist

## Idempotency
- [ ] Re-running the pipeline for the same input/date produces the same output (no `INSERT` without a matching `DELETE`/`MERGE`/`UPSERT` key)
- [ ] Partial-failure re-runs don't double-write or duplicate rows

## Partitioning & incremental processing
- [ ] Partition key matches the query pattern (usually the date/event column most filters use)
- [ ] Incremental loads have an explicit high-water mark (max timestamp/ID processed) stored somewhere durable, not inferred from "yesterday"
- [ ] Late-arriving data has a defined reprocessing window (e.g. "reprocess the last 3 days on every run") rather than being silently dropped

## Schema & contracts
- [ ] Upstream schema changes (added/dropped/renamed columns, type changes) are caught before they silently corrupt downstream tables — see `/data-quality`'s schema-diff check
- [ ] Nullable vs. required columns are declared, not assumed

## Orchestration & retries
- [ ] Task retries are safe given the idempotency answer above — a retried task must not double-count
- [ ] Failure alerts go somewhere a human will see them, not just a log line
- [ ] Backfills use the same code path as regular runs (no separate "backfill script" that drifts from production logic)

## Spark / Delta-specific
- [ ] Writes are idempotent: `MERGE` on a unique key or `replaceWhere` on the partition, never a blind append on retry
- [ ] The `MERGE` source has one row per key per batch, otherwise matches fail or double-apply
- [ ] Expectations (unique, not-null, referential) exist on key columns and run in the pipeline, not just in documentation
- [ ] Full-refresh and incremental paths compute the same thing and differ only in scope
- [ ] No `collect()` / `toPandas()` on large data; shuffles and key skew checked

## Databricks-specific
- [ ] Auto Loader / structured streaming checkpoints are on durable storage, not local disk
- [ ] Job clusters vs. all-purpose clusters used appropriately (job clusters for scheduled pipelines — cheaper, isolated)
- [ ] Delta table `OPTIMIZE`/`VACUUM` scheduled if the table sees heavy small-file writes
