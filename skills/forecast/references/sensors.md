# Sensor data: gaps, bad readings, and filling them

Work in this order: find the bad readings, work out why, decide whether to fill, choose how, prove the choice on gaps you made yourself.

## Find what is really missing

A gap is only one way a reading goes missing. Look for each, per sensor:

| Problem | How it shows | What to do |
|---|---|---|
| Dropout | Empty rows once the series is on a full time grid | Measure gap lengths and when they start |
| Missing-value code | One impossible number repeated (-200, -999, 0, 65535) | Turn into missing |
| Stuck sensor | The same value for longer than the process could hold it | Turn into missing from the first repeat; choose the length by sensor, since a valve can truly stay at 0 |
| Pinned at a limit | Flat top or bottom at the sensor's maximum or minimum | The true value is beyond the limit, not at it. Flag it; do not treat it as exact |
| Spike | One reading far off, back to normal the next | Compare with a rolling median. Check it is not the event you care about |
| Slow drift | Moves away from a nearby sensor over weeks | Recalibrate if there is a reference; otherwise flag |
| Level jump | A step at one time that then stays. Seasons and load usually hide it in the raw plot, so use the check below | Look for a replacement, recalibration, or unit change. Treat before and after separately |
| Clock trouble | Duplicate, out-of-order, or shifted times; an odd hour twice a year | Fix the time first. Store in UTC |
| Device off | Every sensor on one machine silent together | Not a sensor fault. The machine was off, and that is information |

### Find jumps and drift that the seasons hide

A raw plot rarely shows a sensor that started reading 5 degrees high. Take out what explains the value, then look at what is left:

1. For each sensor, predict its value from the other inputs at the same time (load, weather, hour), fitted on an early stretch. This is a check on the sensor, not the forecast.
2. Plot the weekly average of actual minus predicted over the whole period, one line per unit. Also plot each unit minus the average of its sister units.
3. A step that stays is a jump. A slope is drift. One unit moving alone points to its sensor; all moving together points to the process or the season.

Put a date and size on each one, and ask whether anything was replaced that day. Until that is settled, do not trust a fixed alarm limit on that unit: a sensor reading high gives false alarms, and one reading low hides real ones.

Mark bad readings as missing in a new column with the reason. Keep the raw column.

## Ask why it is missing

- **Unrelated to the value** (a network blip): filling is reasonable.
- **Explained by something you measure** (drops out when it is cold, or on one gateway): fill using that.
- **Caused by the value itself** (fails when it overheats): any fill will look too normal. Say so, and keep the gap as an input.

Check by comparing other readings just before a gap with ordinary times. Gaps that cluster before failures may be the best input you have, so always try "is missing" and "time since last reading" as inputs.

## Decide whether to fill

Filling is not always needed. Boosted trees accept missing inputs, and state-space models skip over missing readings. Fill when the method needs it, when a rolling calculation would break, or when someone needs a complete record.

Set the longest gap you will fill, from how fast the signal changes: a slow tank temperature might allow hours, vibration not even seconds. Leave longer gaps empty and flagged.

## Choose how: does it use the future?

This is the mistake that quietly inflates results. At the moment of a forecast, nothing after it exists.

| Method | Uses later readings? | Good for |
|---|---|---|
| Carry the last value forward, up to a limit | No | Short gaps, slow signals; what a live system can do |
| Same time yesterday or last week | No, if taken from the past | Strong daily or weekly cycles, longer gaps |
| State-space model, filtered estimate | No, if its settings are also fitted on the past | Trend and cycle with noise; also gives the uncertainty |
| Other sensors at the same moment (regression, nearest neighbours, MICE) | No, if fitted on the past | Sensors that move together. Useless when they drop out together |
| Straight-line or spline interpolation | **Yes** | Cleaning up history |
| State-space model, smoothed estimate | **Yes** | Best general choice for history |
| Fill backward | **Yes** | Almost never |
| Learned models (SAITS, BRITS, CSDI, in the [PyPOTS](https://github.com/WenjieDu/PyPOTS) library) | **Usually yes** | Many related sensors, lots of data, and simpler methods already beaten |

A method that uses later readings is fine for analysing history and for gaps that closed before the forecast date. In a backtest, cut the data at the forecast date first and fill afterwards, separately for each date. A live system must fill the same way.

Changing the time step is also a choice: sum counts, average temperatures, take the last value of a meter reading, and keep the maximum too if peaks matter. Record how many raw readings went into each step.

## Prove the fill works

1. Take stretches where the truth is known and hide some of it.
2. Hide **blocks with the same lengths as the real gaps**, at the times real gaps happen. Hiding single random points makes straight-line filling look far better than it is.
3. Compare methods by gap length, always including "carry forward" and "same time yesterday".
4. Check the filled stretch varies as much as the real signal. Smooth fills hide peaks and make later ranges too narrow.
5. Then check what matters: does the forecast get better? The fill with the lowest error is not always the one that helps.

## Report

Per sensor: share missing, the reasons, typical and longest gap, how many values each method filled, how many were left empty, and the error on hidden blocks. Never score a forecast on a filled value.
