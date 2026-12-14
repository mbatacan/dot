# Choosing a drift detector

Start simple. Step up only when the simple check cannot see the shift you care about. Detector coverage follows the Alibi Detect docs (Kolmogorov-Smirnov, Cramér-von Mises, Fisher's exact, MMD, LSDD, classifier, uncertainty detectors).

## By data situation

| Situation | Start with (in `drift_report.py`) | Step up to |
|---|---|---|
| Numeric feature | PSI + KS | Cramér-von Mises (`cvm_pvalue`, more sensitive across the whole distribution); Anderson-Darling for tails |
| Categorical feature | PSI + chi-square (`chi2_pvalue`) | Fisher's exact for a 2x2 with expected counts under 5 |
| Many features, joint shift | `--classifier`: AUC near 0.5 means no drift, and the top columns show what moved | MMD with a permutation test (kernel on standardized features); learned-kernel MMD; LSDD |
| Text or images | Embed with a pretrained encoder, reduce with PCA, run `--classifier` on the components | MMD or learned-kernel MMD on the embeddings |
| Time series, seasonal data | Compare the same season's windows | Context-aware MMD (condition on time or season) |
| Streaming | Rolling-window PSI/KS on a schedule | Online MMD / LSDD / CVM, with a chosen expected run time between false alarms |
| Predictions, model confidence | Run the script on the `y_prob` / score column | Classifier or regressor uncertainty detectors: alert only on shifts that reach the model |

## Reading the result

- **Per-feature tests multiply.** With 200 features a few p-values will be small by chance. Use the `*_p_adj` columns (Holm), and see the multiple-comparisons section of `skills/stat-test/references/test-selection.md`.
- **Large windows make tiny shifts significant.** Judge severity by effect size (PSI, classifier AUC), not the p-value.
- **The classifier test catches what per-column tests miss.** Two columns can each look unchanged while their relationship broke. AUC above about 0.6 with clean per-column tests points at a joint shift.
- **Rule out an upstream break first** (schema, units, null handling, feature version) before calling it real-world drift. See Step 2 of `SKILL.md`.
- **Drift is not damage.** Confirm with `/model-eval` on labeled recent data before retraining.

## Advanced detectors: implementation sketch

- **MMD:** compare kernel mean embeddings of the two samples (RBF kernel, bandwidth from the median pairwise distance). The p-value comes from permuting the reference/current labels (about 500 permutations). Cost grows with n squared, so subsample.
- **LSDD:** estimates the squared difference between the two densities directly. Use it when MMD's kernel choice is a problem.
- **Learned-kernel MMD:** train the kernel on half the data to maximize test power, then test on the other half. Needs enough rows to split.
- **Online detectors:** set the expected run time between false alarms first (for example 10 000 steps), then calibrate the threshold against it.

Use `alibi-detect` for these when a project needs them. Add it in that project, not in this plugin. Keep the seed and the permutation count in the run log.
