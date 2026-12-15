# SQL review checklist

## Grain and fan-out (wrong results)
- State each model's grain (one row per what?). Is it enforced by a unique key or a `GROUP BY`?
- Every join: is the right side unique on the join key? A one-to-many join silently multiplies rows and inflates `SUM`/`COUNT`.
- Aggregating after a fan-out join: aggregate each side to the grain first, then join.
- `COUNT(*)` where `COUNT(DISTINCT id)` was meant, and the reverse.
- `DISTINCT` used to hide duplicates from a bad join instead of fixing it.

## NULL semantics
- `NOT IN (subquery)` returns nothing if the subquery yields any NULL. Use `NOT EXISTS`.
- `col = NULL` / `col <> NULL` never match. Use `IS [NOT] DISTINCT FROM` when NULLs should compare equal.
- LEFT JOIN with a filter on the right table in `WHERE` turns it into an inner join. Put it in `ON`.
- `AVG`/`COUNT(col)` skip NULLs. Check that this matches intent.
- Joins on nullable keys drop NULL rows without warning.

## Window functions
- `ORDER BY` inside the window is deterministic (add a tiebreaker), or `ROW_NUMBER()` results are not reproducible.
- Frame defaults: with `ORDER BY`, the default frame is `RANGE ... CURRENT ROW`, so ties are included and "last value" is surprising. Set `ROWS BETWEEN` explicitly.
- Dedup pattern: `ROW_NUMBER() OVER (PARTITION BY key ORDER BY updated_at DESC) = 1`. Confirm the order column can't tie or be NULL.
- Time-series features: windows must look backward only. A frame that includes the current or later rows leaks the label.

## Time
- Postgres: `timestamptz` for event times, not `timestamp`. Check session timezone assumptions.
- Date truncation and boundaries: half-open ranges (`>= start AND < end`), not `BETWEEN` on timestamps.
- Late-arriving data: does the query filter on event time or load time, and is that the right one?

## Incremental / MERGE correctness (Delta, Databricks)
- The incremental filter uses a watermark that can't miss rows (`>=` max with overlap and a unique key, not `>` max).
- `unique_key` is truly unique in the source batch, otherwise MERGE fails or duplicates.
- No new hash or surrogate key where the business columns already identify the row (`rules/sql.md`).
- Re-running the same batch twice yields the same table (idempotent).
- Deletes and updates upstream: does the model handle them, or only inserts?
- Key columns have uniqueness, not-null, and referential checks that run in the pipeline, not just in docs.

## Performance
**PostgreSQL**
- Run `EXPLAIN (ANALYZE, BUFFERS)`. Look for sequential scans on large tables, row estimates far from actuals (stale stats → `ANALYZE`), and sorts or hashes spilling to disk.
- Filter and join columns are indexed. Composite index order matches the query (equality columns first, range last). Wrapping an indexed column in a function defeats the index unless there is an expression index.
- `OFFSET` pagination on big tables: use keyset pagination.
- `SELECT *` in models and views pulls unneeded columns and breaks on schema changes.
- Big CTEs reused many times: check whether `MATERIALIZED` / `NOT MATERIALIZED` changes the plan (PG 12+).

**Databricks SQL**
- Filters on partition or Z-order / liquid clustering columns so files can be skipped.
- Avoid small-file problems on write (`OPTIMIZE`, auto-compact) and unbounded `collect`-style steps.
- Broadcast hints only when the small side is actually small. Skewed join keys need attention.
- Use `catalog.schema.table` fully qualified names, never rely on the default catalog.

## Injection and Python callers
- No f-strings or `%`/`.format` building SQL from user or external input. Use bind parameters (`psycopg` `%s` placeholders, SQLAlchemy `text()` with params, Databricks `:param` markers).
- Identifiers (table/column names) from input go through an allowlist or `psycopg.sql.Identifier`, never string concatenation.
- Credentials come from the environment or a secret store, not from the repo.

## Style (lowest priority)
- CTEs over nested subqueries, one CTE per logical step, named for what it holds.
- Explicit `JOIN ... ON`, no comma joins. Qualify columns when more than one table is in scope.
- Consistent casing and trailing-comma style within a project. Match what is already there.
