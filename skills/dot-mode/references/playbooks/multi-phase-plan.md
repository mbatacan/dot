# Multi-phase plan

1. Write the goal and the stop rule. With decisions still open, `/lock-in` first.
2. Split into phases that each end in a check you can run.
3. Mark the gates that need the user (irreversible or outward-facing).
4. Keep a decision log per `skills/ds-flow/references/decision-log.md`.
5. Run a phase, run its check, then the next. On a failed check, stop and report.
6. Hand a phase to a subagent per `delegation.md`.
7. For unattended execution, continue with `long-run.md`.

Check: each phase can be verified without the next one existing.
