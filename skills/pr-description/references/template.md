# PR description template

Fill every section. Delete the guidance text. Keep the three headings exactly.

````markdown
## Description
<2-4 sentences. The problem or need, the approach at a high level, and anything a
reviewer must know before reading the diff. No file lists.>

## Summary
- <One meaningful change per bullet, grouped by area. Say why, not just what.>
- <...>

<Optional, only if they apply:>
**Decisions and trade-offs:** <what was chosen over what, and why>
**Out of scope / follow-ups:** <what this PR deliberately does not do>

## Results
| Check | Command | Outcome |
|---|---|---|
| Tests | `uv run pytest` | 86 passed |
| Lint | `uv run ruff check .` | clean |
| Types | `uv run ty check` | clean |

**Evidence:** <metrics, before/after, sample output. See guidance below.>

**Not verified:** <what was not run or could not be checked, and why. Write "nothing" only if true.>
````

## DS/ML PRs: results first

For a PR that changes data, features, a model, a metric, or an analysis, Results opens with an artifacts table, before the checks table. Artifacts are metric tables, plots, model and data files, run links, and notebooks. Open each one in this session before listing it; one you cannot open goes in with verdict `not checked`. Non-DS PRs keep the plain template above.

````markdown
## Results
| Artifact | What it shows | How it was checked | Verdict |
|---|---|---|---|
| [Churn baseline run](https://mlflow.example.com/#/experiments/12/runs/abc) | Baseline vs. XGBoost, 5 time-ordered folds | Opened the run; metrics match the table below | matches |
| [AUC by fold plot](https://mlflow.example.com/#/experiments/12/runs/abc/artifacts) | AUC per fold, both models | Opened the image; XGBoost is higher in every fold | matches |
| [Slice metrics table](https://mlflow.example.com/#/experiments/12/runs/abc/artifacts) | AUC by region | Opened the file; the claimed worst slice is the lowest | matches |
| [Cohort notebook](https://github.com/org/repo/blob/ml-pr/notebooks/cohort.ipynb) | Cohort sizes | Link needs login | not checked |

| Model | AUC (mean of 5 folds) | Gap vs. baseline | 95% CI | Test |
|---|---|---|---|---|
| Baseline (logistic) | 0.71 | | | |
| XGBoost | 0.76 | +0.05 (folds: +0.03, +0.04, +0.05, +0.06, +0.07) | 0.03 to 0.07 (t-interval on the paired fold gaps) | Wilcoxon signed-rank, p = 0.06 |

Effect size: Cohen's d_z = 3.2 on the paired fold gaps. With 5 folds the smallest possible p is 0.06, so the test cannot reach 0.05; the call rests on the effect size and interval, and on repeating with more folds. Split: time-based, train to 2025-06, test after. Seed 42.

| Check | Command | Outcome |
|---|---|---|
| Tests | `uv run pytest` | 86 passed |

**Not verified:** the cohort notebook (link needs login); online performance.
````

Every comparison gives the effect size, a confidence interval, and a significance test suited to the data (`/stat-test`), or says why not (for example, too few folds or failures to test). Cite a number only if it matches the opened artifact. Link runs and files behind readable labels; no raw hashes or run IDs in the text. Never commit data or artifacts: link them (run, CI artifact), or attach them by hand.

## Evidence guidance by change type

- **Model or feature change:** a small table of metric vs. baseline (and vs. the previous model), the split and data version, seed, and a linked MLflow run with a readable label. Note slice results if a critical slice moved. Flag any result that looks too good.
- **Data pipeline or SQL change:** row counts before/after, uniqueness and null checks on the key, and a note on grain. State whether it was run against sample or full data.
- **Infra or deployment change:** the `kubectl --dry-run`, `databricks bundle validate`, or build output, and the rollback command.
- **Docs or refactor:** say that behavior is unchanged and what shows it (tests pass before and after).

## Rules

- Evidence is copied from real output. If it was not run, it goes under "Not verified".
- No attribution footer, co-author line, session link, or mention of AI assistance.
- Title: imperative, specific, under about 70 characters (e.g. "Add drift-check skill and PSI report").
