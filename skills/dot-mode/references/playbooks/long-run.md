# Long run

For unattended or multi-phase work.

1. Write the goal, the stop rule, and the actions that need the user (irreversible or outward-facing) up front.
2. Brief any subagent per `delegation.md`.
3. Keep a decision log per `skills/ds-flow/references/decision-log.md`: one row per decision with its evidence.
4. Poll external state at the pace it changes; do not busy-wait. `/wait-for-reset` for rate limits.
5. On a failure, record it and stop at the stop rule; do not retry silently with a different approach.
6. Finish with `/ketchup`-style summary: what changed, what is open, what was not verified.

Check: someone returning cold can see what happened and why from the log alone.
