# Explain the number

Before you trust or report a metric, a speedup, or a timing, know what limits it and what it actually measured.

- Compare to a baseline, on a named split, with spread across folds or seeds.
- A score that looks too good is a leakage suspect until shown otherwise.
- For a speedup, name what limits it, count errors, confirm the work happened and the output matches, and run each side 5 times, alternating. A gap inside the spread is no difference. If 5 runs is too costly (a long Spark job), say how many were run.

Rules behind it: `rules/ml.md`; checklist `skills/model-eval/references/metric-checklist.md`.
