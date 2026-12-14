---
name: sql-review
description: >-
  Review SQL files for analytical correctness — grain, join fan-out, NULL semantics, window
  frames, incremental logic, Postgres performance, and injection in Python callers. PostgreSQL by
  default, Databricks SQL for Databricks projects. Usage: /sql-review <path-or-glob>
---

Review the SQL in: $ARGUMENTS

No argument: review the SQL changed on this branch (`.sql` files and Python that builds SQL). If none changed, ask for a path.

Examples:
- `/sql-review`
- `/sql-review sql/monthly_churn.sql`
- `/sql-review 'models/**/*.sql'`

The argument is a `.sql` file, a directory of SQL, or a glob. If a path is a Python file, review the SQL strings in it and apply the injection checks.

## Step 1: Pick the dialect

PostgreSQL unless the files sit in a Databricks project (`databricks.yml`) or reference Unity Catalog / Delta (`catalog.schema.table`, `MERGE INTO`, `USING DELTA`), in which case use Databricks SQL. Say which one you assumed.

## Step 2: Work through the checklist

`references/checklist.md` covers grain and fan-out, NULL traps, windows, incremental/merge correctness, dialect-specific performance, and injection. Check each item against the actual queries. For every model, state its grain in one sentence before judging the joins, because a query whose grain can't be stated is already a finding.

## Step 3: Verify, don't speculate

If a database connection or sample data is available, confirm fan-out or duplicate-key suspicions with a count query (`COUNT(*)` vs `COUNT(DISTINCT key)` before and after the join), and for Postgres run `EXPLAIN (ANALYZE, BUFFERS)` on a slow query rather than guessing at indexes. If there is no access, label findings as "suspected".

For schema design, RLS, and migrations, defer to a Postgres best-practices skill if one is installed. This skill covers query correctness, not schema.

## Step 4: Report

A findings table with file:line, severity (wrong results / slow / style), and a concrete fix. Wrong-result bugs come first. Do not rewrite the queries unless asked.
