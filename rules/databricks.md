---
paths:
  - "**/databricks.yml"
  - "**/{jobs,pipelines,resources}/**/*.{py,sql,yml}"
  - "**/*{spark,delta,databricks}*.{py,sql}"
---

# Databricks Standards

- Unity Catalog three-level names (`catalog.schema.table`) everywhere. Dev and prod use separate catalogs or schemas.
- PySpark / Spark SQL on Delta. No `collect()` or `toPandas()` on data that does not fit in driver memory.
- Idempotent writes: `MERGE` on a unique key or `replaceWhere` on the partition. Re-running a batch yields the same table. The key is the business columns that identify a row, not a new hash (`rules/sql.md`).
- Explicit schemas at read time. Partition or cluster on filter columns; `OPTIMIZE` tables with heavy small-file writes.
- Scheduled work runs on job clusters. Deploy with Asset Bundles (`databricks.yml`, dev/prod targets). Secrets in secret scopes, never in the repo.
- Register models in Unity Catalog and promote with aliases. Rollback is repointing the alias.
- Skills: `/data-pipeline`, `/deploy`, `/sql-review`.
