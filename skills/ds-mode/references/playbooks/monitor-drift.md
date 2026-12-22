# Monitor drift

1. Pick the reference and current windows; respect seasonality.
2. `/drift-check <reference> <current>`. Pick the detector with `skills/drift-check/references/detector-selection.md`; use `--classifier` for joint shift.
3. Rule out an upstream break (schema, units, nulls, feature version) before calling it real drift.
4. When labels mature, `/model-eval` on the recent window: drift is not damage until metrics or calibration drop.
5. Hand the evidence to the `experiment-analyst` agent to choose: no action, fix upstream, or retrain.
6. Log the decision per `skills/ds-flow/references/decision-log.md`. Retrain and promote are the user's call.

Check: every alert ends in a logged decision with its evidence.
