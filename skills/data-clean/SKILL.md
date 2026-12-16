---
name: data-clean
description: >-
  Agree a cleaning plan and turn it into a tested, reusable module (not notebook edits): nulls,
  duplicates, outliers, types, categories. You choose the treatment each column needs. Usage:
  /data-clean <path> [out=<module_path>]
---

Clean: $ARGUMENTS

No argument: clean the dataset the conversation is about, else the data path in `docs/ml_spec.md`. If neither names one file, ask for the path.

Examples:
- `/data-clean`
- `/data-clean data/raw/customers.parquet`
- `/data-clean data/raw/customers.parquet out=src/churn/etl/clean.py`

The first token is the file path. `out=<path>` is where the cleaning module goes (default: `src/<pkg>/clean.py`, or ask if the layout is unclear).

## 1. Find what needs cleaning, and why it is that way

Work on the training split only, so validation and test rows do not shape the plan. Start from the `/eda` and `/data-quality` findings if they exist. For each problem, ask how it got there before choosing a treatment: a null can mean "none", "not asked", or "lost", and each needs a different answer.

- **Nulls:** keep as a category or flag when being missing means something; impute when it does not; drop the column only when it carries nothing. Above about 60% null, dropping is worth considering. Under about 5%, the choice rarely matters. Options are in `skills/feature-engineering/references/missing-values.md`.
- **Duplicates:** exact copies, and rows that share a key but disagree. The second kind needs a rule for which one wins.
- **Outliers:** separate errors (age 999) from real extremes (the largest customer). The 1.5 x IQR rule finds candidates, not errors; on skewed data it flags good rows.
- **Types:** numbers and dates stored as text, mixed units, lost leading zeros.
- **Categories:** case, spacing, spelling, and rare levels.

## 2. Agree the plan

Show a table: column, problem, rows affected, proposed treatment, why. Ask before dropping a column, removing more than 5% of rows, or imputing a column close to the target. State the rest and go on.

## 3. Write the module

Write one reusable function, `clean(df) -> pd.DataFrame`, safe to call on training data and on new data at serving time.

- Log or return every dropped row and column with the reason.
- Fit any statistic (a median, an outlier bound) on the training split and pass it in. Computing it inside `clean()` leaks test data into training and drifts at serving.
- Convert types with `errors="raise"`, after confirming the column is safe, so a bad value stops the job.

## 4. Check and report

Look at the output with fresh eyes, not only at the problems you planned for. Add a pytest test in `tests/` for each treatment. Report rows and columns before and after, what changed and why, and where the module and its test live.

## Definition of done

1. The cleaning module imports and `clean()` runs on the input file without error.
2. Row count before and after is printed, and every dropped row or column has a logged reason.
3. Each problem in the plan is counted again on the output and is gone, or is listed as left on purpose.
4. No statistic used for imputation or outlier bounds is computed inside `clean()` from the frame it is given (grep for `.median()`, `.mean()`, `.mode()` in the module).
5. No `errors="coerce"` in the module.
6. `pytest` passes on the new tests, which cover every treatment in the plan.
7. Running `clean()` twice gives the same frame as running it once.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun. In the reply, say in one line how many passed, and name only those that failed or could not be checked.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 2 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
