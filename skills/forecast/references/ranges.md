# Forecast ranges

An "80% range" should contain the truth about 80% of the time. Check it; do not assume it.

## Ways to get one

| Method | How | Good when |
|---|---|---|
| Past errors | Collect backtest errors at each distance ahead and add their percentiles to the forecast | Works with any model; the best default |
| Percentile models | Train for the 10th, 50th, and 90th percentile (pinball loss) | Uncertainty changes with the inputs (hour, load) |
| The model's own | ETS, ARIMA, state-space, Bayesian, ready-made models | Available for free; often too narrow, so check |
| Simulated paths | Draw many possible futures | The decision needs a total or a peak over the period |

For past errors, use dates that were not used to fit the model, and keep them recent so the range follows changes.

A range for each hour cannot be added up to give a range for the day. Use simulated paths, or forecast the daily total directly.

## Check it

- **How often the truth falls inside**, against the promise, by distance ahead, by series, and for calm and busy periods. An overall 80% can be 95% at night and 50% at peak.
- **How wide it is.** Of two that keep their promise, the narrower is better.
- Percentiles in the right order, and limits that respect the process (no negative flow).
- Wider after a gap. If the range right after a long dropout is as narrow as usual, the filled values are being treated as real.

## Use it

Pick the percentile from the cost of being wrong: if running short costs four times as much as having too much, plan to the 80th percentile (4 / (4 + 1)), not the middle.

Tell a reader in words: "most likely 62, and 8 times out of 10 between 55 and 71".
