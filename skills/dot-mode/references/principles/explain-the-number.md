# Explain the number

Before you trust or report a metric, a speedup, or a timing, know what limits it and what it actually measured.

- Compare to a baseline, on a named split, with spread across folds or seeds.
- A score that looks too good is a leakage suspect until shown otherwise.
- For a speedup, check it measured the same work (same data, warm cache, same output).

Rules behind it: `rules/ml.md`; checklist `skills/model-eval/references/metric-checklist.md`.
