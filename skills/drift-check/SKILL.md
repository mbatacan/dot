---
name: drift-check
description: >-
  Drift report between a reference and a current table (training vs. recent data, or old vs. new
  predictions) — PSI, KS test, null-rate delta, unseen categories. Usage: /drift-check <reference>
  <current> [cols=<a,b,c>]
---

Check drift for: $ARGUMENTS

No argument: use the reference and current files named in the conversation or in `docs/ml_spec.md`. Drift needs two files; ask for whichever is missing.

Examples:
- `/drift-check`
- `/drift-check data/train.parquet data/scored_2026_10.parquet`
- `/drift-check data/train.parquet data/scored_2026_10.parquet cols=tenure_months,monthly_spend`

The first token is the reference file (training data or a past window), the second is the current file; both are CSV, Parquet, JSON, or Feather. An optional `cols=` restricts the comparison to named columns. If the user only has a table name or a live model, first export both windows to files.

## Step 1: Decide what would matter, then look

Say what the comparison is for (retrain, alert, explain a score change), which columns the model leans on, and what could have changed upstream. That picks the windows, the columns, and the method. Plot the columns that matter before trusting one number for them.

The script below is one tool. Use it for a first pass over many columns of two tables: it computes PSI and the corrected p-values, which are easy to get subtly wrong by hand. Use something else when it fits better: a plot over time for a gradual change, a detector from `references/detector-selection.md`, or the model's own error when labels exist.

```bash
uv run --project "${CLAUDE_PLUGIN_ROOT}" python "${CLAUDE_PLUGIN_ROOT}/skills/drift-check/scripts/drift_report.py" <reference> <current> [--cols a b c]
```

It prints one row per shared column, sorted by PSI: `psi`, `severity` (ok < 0.1, moderate < 0.25, high), `ks_pvalue` and `cvm_pvalue` (numeric), `chi2_pvalue` (categorical), a Holm-adjusted `*_p_adj` for each, `null_delta`, and `unseen_categories`. It also lists columns present in only one table.

Add `--classifier` for a multivariate check: AUC of a model telling the two tables apart (0.5 = no drift) and the columns that separate them. It is slower and subsamples to `--max-rows` per table.

## Step 2: Interpret, don't just relay

- A high PSI on a feature the model barely uses matters less than a moderate PSI on its top feature. Check feature importances if they exist.
- `unseen_categories` and a large `null_delta` are usually upstream pipeline changes, not real-world drift. Say which it looks like.
- Before calling it real-world drift, rule out a schema, unit, pipeline, or model/feature version change.
- Compare like with like: pick windows that respect seasonality. A short current window is noisy, and a long one can hide a recent break.
- PSI says the distribution moved, not that the model got worse. If labels are available for the current window, recommend `/model-eval` on it (metrics and calibration) before retraining.
- With a very large current window, KS p-values are tiny for trivial shifts. Lean on PSI for severity.
- For text, images, joint shift across columns, streaming, or uncertainty drift, pick the detector with `references/detector-selection.md`.
- The PSI bands (0.1, 0.25) are conventions, not laws. If a feature matters a lot, plot reference vs. current and look at the shape (a shifted tail, a new mode) before accepting a band.

## Step 3: Report

Lead with the columns at `high` severity, then `moderate`, and note any schema differences. End with a recommendation (no action / investigate upstream / retrain), and name the retraining trigger if one should be set.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 7 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
