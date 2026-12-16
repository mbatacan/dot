---
name: stat-test
description: >-
  Statistical significance testing, nonparametric by default — distribution and normality checks,
  group comparisons (Mann-Whitney, Kruskal-Wallis, Wilcoxon, Friedman, chi-square), ANOVA with
  residual diagnostics, correlation and association tests, and model-vs-model comparison. Reports
  effect sizes and CIs, corrects for multiple tests, and writes Q-Q and diagnostic plots. Usage:
  /stat-test <distribution|groups|anova|correlate|models> <path> [options]
---

Run a significance test for: $ARGUMENTS

No argument: take the question from the conversation, pick the mode and data file from it, and say which you picked. If no data file can be identified, ask for it.

Examples:
- `/stat-test`
- `/stat-test groups data/train.parquet --value monthly_spend --group plan`
- `/stat-test models cv_scores.csv`

The first token is the mode and the second is the data file (CSV, Parquet, JSON, or Feather). The remaining tokens are options, passed to the script as flags. If the user describes a question without naming a mode, pick one from the table below and say which and why.

Once a train/test split exists, run `distribution`, `correlate`, and `groups` on the training split only, so test rows don't influence which test or features you choose.

Nonparametric tests are the default (`--parametric never`). `--parametric auto` switches to a parametric test only when the assumption checks pass, and the output says which check decided it. Never switch to a parametric test by hand to get a smaller p-value.

## Step 1: Ask the question, then pick the method

Write the question in plain words, what one independent observation is, and the smallest difference that would matter. Plot the data first. If the plot and the size of the difference already answer it, say so; not every difference needs a test.

The script below covers the common cases, with corrections and intervals that are easy to get wrong by hand. If the question does not fit a mode (time series, clustered data, survival, a Bayesian estimate), use the right method from scipy or statsmodels and say why.

| Question | Mode | Required options |
|---|---|---|
| What shape is this column? Is it normal enough to use a parametric test? | `distribution` | `--cols a b` (optional `--fit norm lognorm expon`) |
| Does a metric differ across groups or slices (2 or more, independent or paired)? | `groups` | `--value v --group g` (optional `--pair <id>`, `--unit <id>`) |
| Does the rate of a yes/no outcome (churn, default) differ across groups? | `groups` | `--value <0/1 column> --group g` |
| Two factors, or want ANOVA with residual diagnostics and interactions? | `anova` | `--value v --factors a b` (optional `--pair <id>`) |
| Which features relate to the target, or to each other? | `correlate` | `--cols a b c` (optional `--target t`) |
| Is model A really better than model B or the baseline? | `models` | per-fold scores file and/or `--preds <file> --truth <col>` |

If the data does not exist yet, or a claim about cause rests on data that was not randomized, start with `/experiment`.

If the right test is unclear, read `references/test-selection.md`. It has the decision tree and the pitfalls.

## Step 2: Run it, when a mode fits

```bash
uv run --project "${CLAUDE_PLUGIN_ROOT}" python "${CLAUDE_PLUGIN_ROOT}/skills/stat-test/scripts/stat_test.py" <mode> <path> [options]
```

Common options: `--alpha 0.05`, `--parametric never|auto`, `--out <plot dir>` (default `reports/stat_test/<mode>/`).

Mode specifics:
- `groups`: `--pair <id>` means each id has a value in every group (repeated measures); `--unit <id>` only flags ids that repeat, since independence cannot be tested from data. A non-numeric `--value` runs chi-square, or Fisher for a sparse 2x2 A numeric `--value` holding only 0/1 is a proportion, so it gets the same test plus the rate per group with a Wilson CI. If a 0/1 column is really a numeric flag you want ranked, recode it.
- `anova`: with `--parametric auto` it runs a type II ANOVA, interaction terms and Tukey HSD only if residual normality and equal variance pass. Otherwise it reports Kruskal-Wallis per factor and says interactions were not tested.
- `correlate`: pair types are chosen from column dtypes (numeric/numeric rank correlation, categorical/categorical chi-square, categorical/numeric Kruskal with the correlation ratio). All pairs are Holm-corrected together.
- `models`: the scores file has one column per model and one row per fold (or repeated-CV split). `--parametric auto` needs `--test-train-ratio` for the Nadeau-Bengio correction. McNemar needs a predictions file with the truth column and one column per model.

## Step 3: Read the plots

The script prints the path of every PNG it writes. Read each one with the Read tool and say what it shows, as evidence for or against the test's assumptions:
- Q-Q plots: S-curves and tail lift mean skew or heavy tails; a single point far off the line is an outlier.
- Residuals vs fitted: a funnel means unequal variance; a curve means a missing nonlinear term.
- Box plots: compare spread and overlap before trusting a p-value; look for outliers driving a result.
- Interaction plot: non-parallel lines mean the main effects can't be read alone.
- Heatmap and scatter: look for nonlinear or clustered relationships that a rank correlation summarizes badly.

## Step 4: Report

- Lead with the effect size and its CI, then the p-value (`p_adj` when several tests were run).
- For a yes/no outcome, lead with the rates and their gap, then the test. Cramér's V is small by construction, so judge size from the rate gap and its CI.
- State which test ran, why (which checks passed or failed), and the independence assumption in one sentence.
- Rows with missing values are excluded, never imputed, and the Notes say how many and from which columns. Repeat that in the report. Missingness that tracks the group or target can bias the result, so recommend looking at it before trusting the test.
- Say plainly when a result is significant but tiny, or large but not significant (low power).
- Don't claim a cause. Association tests, and A/B tests without randomization, can't show one.
- If a plot contradicts a test (for example, a normality test passed but the Q-Q plot shows a clear outlier), say so and recommend what to do.
