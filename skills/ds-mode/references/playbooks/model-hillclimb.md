# Model hillclimb

Follow `skills/model-dev/references/hillclimb.md`; do not restate it here.

Out of ideas: `/model-toolbelt` for what to try next on tabular data; `/mlflow-compare` to rank the attempts.

Entry checklist: one metric and direction chosen, split frozen, baseline row logged, stop rule written (target plus minimum attempts), test set untouched.

When you report a number, run it through `skills/model-eval/references/metric-checklist.md`. Log each attempt per `skills/ds-flow/references/decision-log.md`.

Check: the final gain clears fold noise, the leakage audit is clean, the test set was used once.
