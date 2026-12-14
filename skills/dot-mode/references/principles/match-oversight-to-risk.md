# Match oversight to risk

How much checking a step gets depends on whether it can be undone and whether it can be verified.

- Reversible and checkable: proceed, then check.
- Reversible but hard to check: proceed, then get an independent review.
- Irreversible or outward-facing: stop at a human gate.

Gates in DS work: reading test-set scores, repointing a Unity Catalog alias, writing to a prod catalog, deploying to prod, choosing a Databricks profile, sending a readout to stakeholders.

Playbook: `delegation.md`.
