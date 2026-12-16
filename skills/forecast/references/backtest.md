# Testing a forecast on past periods

Score a forecast the way it will be used: from a past date, with only what had arrived, over the full horizon.

## Set it up

- **Forecast dates:** pick several, spread over the conditions that matter (seasons, weekends, busy and quiet). Three is a minimum; more when each is cheap. One good month proves little.
- **Cut-off:** training ends at the forecast date minus the data delay. A row whose target is only known later than that stays out, so with a 7-day target the last 7 days of rows are not usable yet.
- **History:** grow it with each date by default. Use a fixed recent window if old data describes a process that has changed, and compare the two.
- **Refit everything at each date:** filling, scaling, input selection, and the model. Fitting any of them once on all data leaks.
- **Locked test period:** the latest stretch, at least one full horizon and ideally one full season. Used once, at the end.
- **Many series:** all series share the same forecast dates. If new machines or sites will appear, also hold some out completely.
- **Choosing and judging are separate:** tune on earlier dates, report on later ones.

Shuffled cross-validation is wrong here. Neighbouring rows are nearly copies, so the model is tested on what it has seen.

## Score it

| Measure | Use when | Watch for |
|---|---|---|
| MAE | Default; same units as the target | Aims at the middle value, so it can under-forecast spiky demand |
| RMSE | Large misses cost much more | One spike can decide the ranking |
| WAPE (total error over total actual) | Many series, a percentage is wanted | Large series dominate |
| MASE or RMSSE (error relative to a simple forecast) | Comparing series of different sizes | Below 1 beats the simple forecast as measured on the training period; still score the baseline on the test dates |
| Pinball loss | Ranges or percentiles | Compare at the same percentiles |
| MAPE | Only if actuals are never near zero | Explodes near zero and rewards forecasting low |

Report by distance ahead, not only the average: an average over 48 hours can hide that only the first 6 are any use. Show every forecast date, not just the mean, and give the average bias, since a small steady bias adds up.

Errors from overlapping forecasts are not independent. When claiming one model beats another, compare them per forecast date and give the spread. With few dates, say the result is tentative.

## Signs of a leak

- Error barely grows with distance ahead.
- The model is far better than "last value" one step ahead on a noisy signal.
- Results collapse when inputs are cut at the forecast date and recomputed. Do that for a few dates as a test: the values must match the ones used in training.
- The forecast is the real series shifted by one step: it learned to repeat the last value.
