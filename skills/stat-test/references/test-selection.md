# Choosing a significance test

## Why nonparametric is the default

Parametric tests (t, ANOVA, Pearson) assume roughly normal data or residuals, equal variances, and independent observations. The first two can be checked, and the checks have limits. The third is a design question. Rank-based tests drop the normality assumption, lose little power when the data really is normal, and are safer when it is skewed or has outliers. So: nonparametric first, parametric only when the checks pass.

## Decision tree

1. **What is the outcome?** Numeric → step 2. Categorical → chi-square of independence (Fisher exact for a 2x2 with expected counts below 5). Effect size: Cramér's V.
2. **Are the observations paired or repeated?** The same user, patient, or fold appears in each condition → paired methods. Otherwise independent.
3. **How many groups?**

| | 2 groups | 3+ groups |
|---|---|---|
| Independent, default | Mann-Whitney U | Kruskal-Wallis, then pairwise Mann-Whitney with Holm |
| Independent, checks pass | Welch t | One-way ANOVA + Tukey (equal variances) or Alexander-Govern + Welch pairwise with Holm |
| Paired, default | Wilcoxon signed-rank | Friedman, then pairwise Wilcoxon with Holm |
| Paired, checks pass | Paired t | Repeated-measures ANOVA |

4. **Two factors, or interactions?** Factorial ANOVA (type II) with residual diagnostics. No simple nonparametric equivalent exists: the aligned rank transform (ART) is the usual route, or transform the outcome (log) and re-check.
5. **Relationship between two columns?** Spearman (monotone), Kendall (small n or many ties), Pearson only when both columns are normal and the relationship is linear. Categorical vs numeric: Kruskal-Wallis with the correlation ratio.
6. **Comparing models?** Paired Wilcoxon on per-fold scores, Friedman for more than two models, McNemar on one test set's predictions.

## Reading the assumption checks

- **Normality tests** (Shapiro-Wilk up to n=5000, D'Agostino above): at large n they reject tiny departures; at small n they miss big ones. Use them with skew, kurtosis, and the Q-Q plot, not alone.
- **Q-Q plot patterns:**
  - Points on the line: normal.
  - Upward curve at the right: right skew (lognormal, counts, durations). Try a log transform.
  - S-shape: heavy tails.
  - A few points far from the line: outliers; look at those rows before choosing a test.
- **Equal variance:** Brown-Forsythe (Levene centred on the median). A funnel in the residuals-vs-fitted plot is the visual version.
- **Independence:** cannot be tested from the data. Ask how the rows were generated. Repeated users, shared sessions, the same site or patient across rows, time series with autocorrelation, and overlapping CV folds all break it. Fix by aggregating per unit, using paired methods, or using mixed/cluster-aware models. Pass `--unit <id>` to flag repeated ids.

## What the tests actually say

- **Mann-Whitney** tests whether a random value from one group tends to exceed one from the other (stochastic dominance). It is a test of medians only when the group shapes match, so report Cliff's δ rather than "medians differ".
- **Kruskal-Wallis** is the same idea for 3+ groups. A significant result says some group differs, so use the pairwise table to find which.
- **ANOVA** significant main effects with a significant interaction cannot be read alone: read the interaction plot.
- A p-value is not the probability the hypothesis is true, and a non-significant result is not evidence of no effect (it may be low power).

## Effect sizes and intervals

Always report one. Rules of thumb are guides, not rules, and depend on the field.
- Cliff's δ / rank-biserial: |0.11| small, |0.28| medium, |0.43| large.
- Cohen's d: 0.2 small, 0.5 medium, 0.8 large.
- η² / ω² / ε²: 0.01 small, 0.06 medium, 0.14 large.
- Cramér's V and correlations: depend on the table size and domain.
- CIs are seeded percentile bootstraps (median difference for rank tests, mean difference for parametric ones).

## Multiple comparisons

Every extra test, metric, slice, or feature pair raises the chance of a false positive. This skill applies Holm correction within one call (`p_adj`). Across separate calls you are the one who must count. State the number of looks. For a screen over hundreds of features, treat survivors as candidates to confirm, not findings.

## Big n, small n

- Large n: nearly everything is significant. Judge by the effect size and CI, and ask whether it would change a decision.
- Small n: low power and wide CIs. An exact Wilcoxon with 5 pairs can't go below p=0.0625, and the models mode warns when this happens. Use repeated CV for more paired scores.

## Comparing models

- Per-fold CV scores are not independent (folds share training data). A plain paired t-test on them is anti-conservative. Use Wilcoxon, or the Nadeau-Bengio corrected t when you have the test/train ratio.
- McNemar compares two classifiers on one test set. It reflects that sample, not training variability.
- Use the same splits for every model. Pick the comparison before looking at the test set, and touch the test set once per candidate family.

## A/B tests and experiments

- Choose the test, alpha, and sample size before looking. Peeking and stopping when p dips below alpha inflates false positives.
- Randomize at the unit that shares behavior (user, not session) and analyze at that unit.
- Check sample ratio mismatch (are the group sizes what the design intended) before the outcome test.
- With heavy-tailed outcomes (revenue), a rank test answers a different question from "did mean revenue change". Say which one you tested.

## Opt-in alternatives (not run by default)

- A **permutation test** makes almost no distributional assumptions and works for any statistic. Reach for it when the usual tests don't fit the statistic you care about.
- A **bootstrap CI** on the statistic of interest (mean, a quantile, a ratio) is often more informative than a p-value.
