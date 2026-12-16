# Forecasting models to reach for

Start at the top and move down only when the backtest pays for it.

| Step | Models | Good when | Watch for |
|---|---|---|---|
| 1. Simple | Last value, same as last season, recent average | Always, as the bar to beat | Often hard to beat for short horizons |
| 2. Classical, one series at a time | ETS, ARIMA, state-space (`statsmodels`) | Few series, clear cycles, a need for ranges and an explanation | Several cycles at once; slow on thousands of series |
| 3. Boosted trees over all series | LightGBM or XGBoost on lags, calendar, and other inputs | Many related series, useful extra inputs, missing inputs | Trends beyond the training range; leaks in lags |
| 4. Ready-made forecasting models | See below | Little history, a quick strong comparison, many series | Licence, size, speed; may have seen public test data |
| 5. Neural networks trained on your data | N-HiTS, TFT, PatchTST | A lot of series and history, steps 3 and 4 already beaten | Tuning cost; seldom worth it on small data |

Averaging two different kinds (a classical one and trees) is often a cheap gain. Check it on the backtest like any other model.

**Several steps ahead:** one model per distance, or one model with the distance as an input, is the safer default. Feeding each forecast into the next is simpler but errors build up, so test it over the full horizon.

**Bayesian state-space models** (PyMC) suit little data, groups that should share strength, known physical limits, or a need for full uncertainty.

## Ready-made models

Trained on many public series, used with no training on yours. Feed them history up to the forecast date and score them in the same backtest as everything else. Licences below are for the downloadable weights, checked December 2026. Check again before using one.

| Model | Weights licence | At work? | Notes |
|---|---|---|---|
| [Chronos-3 and Chronos-2](https://github.com/amazon-science/chronos-forecasting) | Apache-2.0 | Yes | Several related series, extra inputs, ranges |
| [TimesFM 2.5](https://github.com/google-research/timesfm) | Apache-2.0 | Yes | One series at a time; ranges |
| [TimesFM 3.0](https://github.com/google-research/timesfm) | Non-commercial | **Not the downloaded weights.** Google allows commercial use only through its cloud services | Several related series, past and future inputs, ranges. Fine for learning and personal projects |

For any other model, read the licence of the weights, not only the code: they often differ. A hosted service also means sending data out, which needs approval.

They expect an even time step. Some fill gaps silently, so fill and flag them yourself first (`sensors.md`).

## Other time series jobs

| Job | Start with | Then |
|---|---|---|
| Spot odd readings | Limits from the process; distance from a rolling median | Forecast and flag what falls outside the range; Isolation Forest on window summaries; matrix profile for odd shapes |
| Find when behaviour changed | Plot; compare windows before and after | Change-point detection (`ruptures`) |
| Label a stretch (normal, worn, faulty) | Summary numbers per window, then boosted trees | MiniRocket (`aeon`). Split by machine, never by window |
| Time until failure | Failure rate by age | Survival models (`scikit-survival`), since machines still running are not failures yet |

For fault spotting, count false alarms per week and how early real faults are caught. Accuracy says little when faults are rare.
