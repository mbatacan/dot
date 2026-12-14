# Metric checklist

Run this before you report, compare, or act on a model number. Answer each question with evidence from a run, not from reading the code. For a quick look the user asked for, answer questions 3 and 4 and say it is one run.

1. **Why not higher?** Name what limits the score: label noise, missing signal in the features, too little data, or the ceiling of the metric. A learning curve, a per-slice table, or the audit's importances give evidence. If you cannot say why it is not better, you do not know what you measured.
2. **Was every side given the same effort?** A tuned candidate against a default baseline compares tuning budgets, not models. Give both the same search budget, the same features, and the same split.
3. **Is it too good?** AUC above 0.99, or a score far above the baseline on a hard problem, is a leakage suspect until proven otherwise. Run `/feature-engineering` with the audit, and check duplicates and group or time overlap across the split.
4. **Did the evaluation happen as intended?** Every row was scored, on the intended split, with no test rows used for tuning, early stopping, or threshold choice. Count rows in and out, and the number of times the test set was touched.
5. **Does it reproduce?** Report the spread across folds or seeds. A gap smaller than that spread is no measurable difference. Use `/stat-test models` on the per-fold scores for the comparison, with the effect size and CI.
6. **Does it matter?** Check the metric the decision uses, not only the headline one, and the slices (`/model-eval --slice-col`). Say what the gap is worth in the decision's own units.
7. **Is the number what the user will see?** Probabilities that are consumed need calibration (`references/calibration.md`). The threshold is picked after calibrating, on held-out data.

## Report

- Lead with the verdict: better, worse, no measurable difference, or inconclusive.
- Give the number with its unit, the fold or seed count, the spread, and the limiter.
- Call it inconclusive when you cannot answer 3, 4, or 5. Name which one.
