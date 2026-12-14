# Make it idempotent

A job that runs twice must leave the same result as running once.

- Write with `MERGE` on a key or `replaceWhere` on a partition, not append.
- Set seeds and output paths so a rerun overwrites the same artifact.
- Check by running it twice and comparing counts.

Rule behind it: `rules/databricks.md`.
