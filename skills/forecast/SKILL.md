---
name: forecast
description: >-
  Forecast a value over time, including sensor readings with dropouts: set the horizon and what is
  known when, handle gaps honestly, beat a seasonal baseline, test on several past periods, and report
  ranges. A guide; you choose the method. Usage: /forecast <path> [target=<column>] [horizon=<N unit>]
---

Forecast: $ARGUMENTS

No argument: forecast the series the conversation is about, else the target in `docs/ml_spec.md`. If neither names a file and a target, ask.

Examples:
- `/forecast`
- `/forecast data/demand.parquet target=units horizon=14 days`
- `/forecast data/pump_sensors.csv target=temperature horizon=6 hours`

This is a guide, not a script. The steps are in order because each one can invalidate the next, but how deep to go and which method to use is yours to judge. Open a reference only when its step needs it.

## 1. Pin down the question

Write these down before any code. Ask for the ones the data cannot answer:

- **Decision:** what someone does with the forecast, and whether being too high or too low costs more.
- **Horizon:** how far ahead, in time units, and whether every step matters or only the last.
- **Delay:** how late a reading arrives. A 6-hour forecast on data that lands 2 hours late is an 8-hour forecast.
- **Known when:** for every input, whether its future value is known at forecast time (calendar, schedule), only forecast (weather), or not known at all (other sensors).
- **Series:** one or many, and whether new ones will appear after launch.

If the goal is to spot faults or label events, not to predict a value, say so: steps 2 and 4 still apply, the rest changes (see "Other time series jobs" in `references/models.md`).

## 2. Look at the clock, then the values

Plot the raw series before anything else, whole and zoomed to a few cycles. Check that timestamps are unique, ordered, evenly spaced, and in one time zone. Put the series on a full time grid so that a missing reading is a visible empty row. Never drop empty rows and carry on: that glues together moments that were not next to each other.

Then look for trend, daily and weekly cycles, and the period you can trust.

## 3. Deal with gaps and bad readings

For sensor data, or any series with gaps, read `references/sensors.md`. The four rules that matter most:

- **Find out why it is missing** before filling it. A stuck sensor or a code like -999 is a missing value that does not look like one.
- **Check each sensor against what should explain it,** over the whole period. A replaced or drifting sensor hides behind the seasons in a raw plot.
- **Fill only with what was known at the time.** Interpolating or smoothing across the forecast date uses the future.
- **Never score against a filled value,** and report how many values were filled, by which method.

## 4. Build the test before the model

Copy how the forecast will be used: stand at a past date, use only what had arrived by then, forecast the full horizon, move forward, repeat. Keep the latest stretch as the locked test period. Details and the number of dates to use: `references/backtest.md`.

## 5. Beat the simple forecast

Score two baselines first: "same as the last value" and "same as last season" (yesterday, last week, last year). Add whatever is used today, if anything. Many models do not beat these, and that is a result worth reporting.

Then go up one step at a time, and stop when the next step does not pay. Candidates, including ready-made forecasting models and their licences: `references/models.md`. Inputs and their leaks: `references/features.md`.

## 6. Give a range, not just a number

Most decisions need to know how wrong the forecast could be. Produce a range, then check on the past periods that it holds as often as it claims, at each distance ahead: `references/ranges.md`.

## 7. Report

Lead with whether it beats the baseline, by how much in the target's own units, and whether that is enough for the decision. Show the forecast against what happened for a good period and the worst one. Break error down by distance ahead, by series, and by whether the inputs had gaps. Say when it fails, and what would trigger a retrain.

## Definition of done

1. Horizon, data delay, and time step are written down with units.
2. Every input is marked as known ahead, forecast, or past only, and no past-only input is used beyond the forecast date.
3. Duplicate timestamps, gaps, stuck values, and missing-value codes are each counted, and each sensor was checked for jumps and drift with other inputs taken into account. Each is reported, or reported as none found.
4. Values filled are counted by method, no fill crosses a forecast date, and no filled value is scored.
5. Last-value and seasonal baselines are scored on the same dates and rows as the model.
6. The model is tested from at least three past dates, with the spread across them shown.
7. Error is reported by distance ahead, in the target's units.
8. If ranges are given, how often the truth fell inside is compared with what was promised.
9. The final test period was used once, or is stated as not yet used.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun. In the reply, say in one line how many passed, and name only those that failed or could not be checked.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 5 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
