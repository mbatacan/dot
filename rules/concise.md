# Concision

Less code, fewer words. A shorter diff that does the same job is the better diff.

- Code: no helper used once, no branch for a state that cannot happen, no wrapper that only renames, no option nobody asked for. Reuse what exists before adding.
- Comments say why, never what. Delete a comment that restates the next line.
- Docstrings are sized to the function (see `python.md`): one line for helpers, none if the name says it.
- Docs, specs, and PR text lead with the outcome. No filler, no restated headings, no list that repeats the diff.
- Replies: the outcome first, evidence next, then what was not verified. No narration of steps.
- Plain names and words, one layer past standard ML/data science vocabulary. Names (functions, columns, files, features, metrics) should make sense to a manager or stakeholder with general background: `monthly_churn_rate`, not `temporal_attrition_propensity_estimator`. Use common terms (train, score, split), not coined ones. If a term needs a gloss, use the plainer word. No `Manager`, `Handler`, `Processor`, or `Helper` suffixes that name nothing.
- Write for a person. Never show a commit hash, run ID, or digest in docs, comments, docstrings, names, replies, or PR text. When a reader or an agent needs the exact one, put it in a link's address behind a readable label: `[churn baseline run](<url>)`. Call a pull request by what it holds, with the number after ("the year recap, PR 12"), never the number alone. Machine records (MLflow tags, image digests, lock files, agent-to-agent handoffs) keep the raw value.
- Use `/clean code` to find cuts and `/clean prose` to find stock phrases and unsupported claims before opening a PR.
