# Verifiable units

Split work into steps that each end in a check, and run the check before the next step.

- One logical change per commit or PR.
- For a long job, a cheap check at each stage (row counts, null rates) catches breaks early.
- Order the steps so each one proves the one before it.

Playbook: `multi-phase-plan.md`.
