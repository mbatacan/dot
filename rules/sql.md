---
paths:
  - "**/*.sql"
  - "**/{dbt,sql,queries,migrations,alembic}/**"
---

# SQL Standards

PostgreSQL first; Databricks SQL (Spark SQL on Delta, Unity Catalog) for Databricks work.

- State a query's grain (one row per what?) before writing joins. Check that join keys are unique on the side you expect.
- Key tables on the business columns that already identify a row. Add a generated or hashed key only when no such key exists or a measurement shows it is needed, and say which.
- CTEs over nested subqueries, one logical step each. Explicit `JOIN ... ON`, qualified columns, no `SELECT *` in models or views.
- `NOT EXISTS` over `NOT IN (subquery)`. Filter the right table of a LEFT JOIN in `ON`, not `WHERE`.
- Half-open time ranges (`>= start AND < end`). Postgres event times are `timestamptz`.
- Never build SQL with f-strings from external input. Use bind parameters; allowlist identifiers.
- Databricks: fully qualified `catalog.schema.table`, idempotent writes (`MERGE` / `replaceWhere`), filter on partition or clustering columns.
- Verify performance with `EXPLAIN (ANALYZE, BUFFERS)` (Postgres) instead of guessing at indexes.
- Use `/sql-review` for a full pass.
