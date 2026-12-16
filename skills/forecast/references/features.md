# Inputs for a forecast

For every input, ask: at the moment of the forecast, would I have this number?

| Kind | Examples | Rule |
|---|---|---|
| Known ahead | Hour, weekday, holiday, planned maintenance, set point | Use its future value |
| Forecast by someone else | Weather | Train and test on the forecast issued at the time, not what actually happened. If only actuals exist, say the result is optimistic |
| Past only | The target, other sensors | Only up to the forecast date minus the delay |
| Fixed | Machine type, site | Safe, if it was true at the time |

## Worth trying, cheapest first

- **Earlier values:** the most recent usable ones, plus the same time one cycle back (24 hours, 7 days). For a forecast `h` steps ahead, no value newer than `h` steps before the target, plus the delay.
- **Recent summary:** average, spread, minimum, maximum, and slope over a short and a long window that ends at the forecast date.
- **Change:** difference from the same time yesterday; the short average over the long one.
- **Calendar:** hour, weekday, holiday, shift pattern.
- **Sensor health:** is missing, time since last real reading, share of the window that was filled, hours since maintenance or replacement.
- **Between sensors:** the difference or ratio of two that should move together. Often a better fault signal than either alone.
- **Cycles in fast signals:** strength in a few frequency bands, for vibration or sound.

## Traps

- A rolling window that includes the row being predicted.
- Averages per machine or site worked out over all dates.
- Trees cannot predict beyond the values they were trained on. With a trend, predict the change from the last value, or remove the trend first.
- An event recorded late with an earlier timestamp. Use the time it was recorded, not the time it happened.
