---
name: data-quality
description: >-
  Decide whether a table can be trusted for its purpose: one row per what, keys, nulls, row counts,
  types, allowed values, freshness, and schema changes. You choose the checks that fit the data. Usage:
  /data-quality <path-or-table> [key=<col>] [expected_rows=<N>]
---

Check the quality of: $ARGUMENTS

No argument: check the dataset the conversation is about, else the data path in `docs/ml_spec.md`, with the key and row count the spec states. If neither names one file, ask for the path.

Examples:
- `/data-quality`
- `/data-quality data/raw/orders.parquet`
- `/data-quality data/raw/orders.parquet key=order_id expected_rows=120000`

The first token is the file or table; `key=<col>` is the key (several columns joined with commas); `expected_rows=<N>` is the row count to compare with.

This is a guide, not a script. A check is worth running when its failure would change what someone does with the table.

## Start from the use

Say what the table is for, what one row is, and what would hurt most if it were wrong. That decides which checks matter and how strict to be.

## What to check

- **One row per what:** the key is unique and never null. No key given: find the columns that identify a row, and say so.
- **Amount:** row count against what is expected, last load, or the source. A gap over about 10% needs a reason. Look by day or batch too, since a missing day hides in a total.
- **Nulls:** rate per column, and whether it changed. Over 5% usually deserves a question and over 1% a mention, but a column can be rightly sparse, and 0.1% on a key is a failure.
- **Types:** numbers or dates stored as text, mixed formats, ids that lost leading zeros.
- **Values:** impossible or out-of-range values, unexpected categories, codes standing in for missing.
- **Agreement:** columns that should agree do (end after start, parts sum to the total), and keys exist in the tables they point to.
- **Freshness:** the newest event time, and whether that is late.
- **Schema:** columns added, dropped, or retyped since last time. If `schemas/` holds a saved schema, compare with it. If not, offer to save one.

Use SQL for a table and pandas for a file. Count on all rows; a sample misses rare duplicates.

## Report

Lead with the verdict: usable, usable with named limits, or not usable for this purpose. Then the failures, worst first, each with its count, an example row, and the likely cause. Give the threshold you used wherever a check passed or failed on one. Report only: fixes go to `/data-clean` or upstream.

## Definition of done

1. The key is named and its duplicate and null counts are printed from all rows.
2. Every kind of check above was run, or is listed as not applicable or not possible, with the reason.
3. Each failure has a count and an example row.
4. Each pass or fail states its threshold and why it fits this column.
5. The verdict names the purpose it was judged for.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun. In the reply, say in one line how many passed, and name only those that failed or could not be checked.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 2 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
