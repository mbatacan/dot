# Forecast

Predicting a value over time, including from sensors. `/forecast` holds the detail; this sets the order and who checks what.

1. `/ds-flow status`. With no `docs/ml_spec.md`, run `/ds-ml-planning` for the decision, horizon, data delay, and what is known when.
2. `/data-quality` on the raw series, then step 2 and 3 of `/forecast`: the clock, gaps, stuck values, missing-value codes. Read `skills/forecast/references/sensors.md` if any reading comes from a device.
3. Lock the latest stretch as the test period. This is the user's call.
4. Build the test on past dates (`skills/forecast/references/backtest.md`) and score the two simple baselines before any model.
5. Choose the filling method by hiding blocks like the real gaps, filling separately at each forecast date.
6. Go up the model list one step at a time; keep a step only if it beats the one below on most dates.
7. Add ranges and check they hold. `/ml-review` for anything that uses the future.
8. `/explain-model` for the readers, then `deploy.md` and `monitor-drift.md`, watching sensor health as well as error.

Check: the model beats the same-as-last-season forecast on the same dates and rows, and cutting the data at a past forecast date gives the same inputs as training used.
