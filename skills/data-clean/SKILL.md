---
name: data-clean
description: >-
  Produce a reproducible data-cleaning module (not ad-hoc notebook edits) — null strategy per
  column, dedup, outlier policy, dtype coercion, categorical normalization. Usage: /data-clean
  <path> [out=<module_path>]
---

Clean: $ARGUMENTS

No argument: clean the dataset the conversation is about, else the data path in `docs/ml_spec.md`. If neither names one file, ask for the path.

Examples:
- `/data-clean`
- `/data-clean data/raw/customers.parquet`
- `/data-clean data/raw/customers.parquet out=src/churn/etl/clean.py`

Parse the arguments: the first token is the file path; an optional `out=<path>` names where to write the cleaning module (default: `src/<pkg>/clean.py`, or ask if the project layout is unclear).

## Step 1: Profile

```bash
uv run --project "${CLAUDE_PLUGIN_ROOT}" python "${CLAUDE_PLUGIN_ROOT}/skills/data-clean/scripts/clean_profile.py" <path>
```

Run it on the training split only, not the full dataset, so val/test rows don't shape the plan. This proposes a null-handling strategy per column, flags duplicate rows, IQR-method outlier candidates, and object columns that look numeric. It's a proposal, not a decision — the actual strategy depends on domain knowledge the script doesn't have.

## Step 2: Confirm the plan with the user

Present the profile. For anything non-obvious (dropping a column, dropping >5% of rows to outlier removal, imputing a column that looks target-adjacent), ask before proceeding rather than picking silently — per this project's "Think Before Coding" default.

## Step 3: Write the cleaning module

Write a single, reusable function — not inline notebook edits — e.g.:

```python
def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Apply the agreed cleaning steps. Must be safe to call on train and
    on new/serving data without re-fitting anything (no imputer means/modes
    computed from `df` itself if this will run on data at inference time —
    fit those upstream in a Pipeline instead and pass them in).
    """
    ...
```

Rules:
- Never silently drop rows/columns — log or return what was dropped and why.
- Any statistic used for imputation (median, mode) or outlier bounds that will also apply to future/serving data must be **fit on train only** and passed in or stored — don't recompute it inside `clean()` from whatever DataFrame happens to be passed, or you'll leak validation/test statistics into training and drift silently at serving time.
- Keep dtype coercions explicit (`pd.to_numeric(..., errors="raise")` after the profile has confirmed the column is safe to coerce — not `errors="coerce"` silently in production code).

## Step 4: Verify

Run the module against the input file and re-run `clean_profile.py` against the *output* to confirm the flagged issues are resolved. Write a pytest test for `clean()` covering at least: a null-heavy column, a duplicate row, and one outlier case, in `tests/` mirroring the project's structure.

## Step 5: Report

Summarize what changed (rows dropped, columns dropped/imputed/coerced) as a before/after diff, and where the module and its test now live.

## Definition of done

1. The cleaning module imports and `clean()` runs on the input file without error.
2. Row count before and after is printed, and every dropped row or column has a logged reason.
3. Re-running `clean_profile.py` on the output no longer flags the issues the plan listed.
4. No statistic used for imputation or outlier bounds is computed inside `clean()` from the frame it is given (grep for `.median()`, `.mean()`, `.mode()` in the module).
5. No `errors="coerce"` in the module.
6. `pytest` passes on the new test, which covers a null-heavy column, a duplicate row, and an outlier.
7. Running `clean()` twice gives the same frame as running it once.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun, then report one line of pass or fail with its evidence, plus anything not verified.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 2 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
