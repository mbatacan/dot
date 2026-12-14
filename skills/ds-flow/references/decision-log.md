# Decision log

For long, unattended, or multi-phase work (a hillclimb, a sweep, an overnight run) keep one TSV, one row per decision, so a reviewer can audit it later. The spec's "Decisions log" table in `docs/ml_spec.md` holds stage-level decisions; this file holds the fine-grained trail underneath. Keep it out of the repo tree (gitignored) unless the stakes need an auditable record, then commit it.

Cells stay single-line. Evidence is a pointer, not prose.

| Column | Contents |
|---|---|
| `ts` | ISO 8601 timestamp |
| `stage` | the ds-flow stage or workstream |
| `by` | `main`, an agent name, or `user` |
| `decision` | what was chosen or done, one line |
| `why` | the reason in plain words |
| `evidence` | MLflow run id, `file:line`, commit SHA, PR number, or artifact path |
| `result` | outcome: `kept`, `reverted`, `gate green`, `inconclusive`, `open` |

Example:

```
ts	stage	by	decision	why	evidence	result
2026-10-13T09:02Z	4 model	main	added missing indicator for income	churn is 50% when income is missing	run 8f3a, notebooks/churn.ipynb cell 12	kept (+0.021 AUC, above fold noise)
2026-10-13T09:40Z	4 model	experiment-analyst	dropped support_calls	tested whether it carried signal	run 91c2	reverted (-0.004, within noise)
```

Read the log before each new attempt so a rejected idea is not retried. Never write a row without evidence.
