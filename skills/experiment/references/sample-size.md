# How many do I need?

Four numbers are tied together: sample size, the size of the change, the false-alarm rate (usually 5%), and the chance of spotting a real change (usually 80%). Fix three and the fourth follows.

## The size of the change decides everything

In order of preference:

1. **The smallest change worth acting on.** Work it out from money, safety, or effort: "below 1 point it does not pay for the rollout".
2. **An earlier result,** treated with suspicion: results that got noticed tend to be too large. Use a range.
3. **A rule of thumb** ("a small effect is 0.2"). Last resort, and say so.

Halving the change you want to detect needs about four times the sample.

Never report a single number. Give a table: the change, the units needed, the weeks it takes.

## Getting the number

`statsmodels.stats.power` covers the standard cases: `NormalIndPower` with `proportion_effectsize` for two rates, `TTestIndPower` for two averages. Take the starting rate or the spread from your own recent data, over the same length of time the experiment will use.

Simulate when the design is not standard (groups of units, repeated readings, skewed spend, a ratio):

1. Build fake data from your own history, and add the change you want to detect.
2. Run the exact analysis you plan to use.
3. Repeat 1,000 times or more. The share that finds the change is your chance of spotting it.
4. Do it again with no change added. It should find something about 5% of the time; if not, the analysis is wrong.

## Adjustments people forget

- **Groups of units:** with equal-size groups, multiply the sample by about `1 + (m - 1) x r`, where `m` is units per group and `r` is how alike units in a group are. With 50 per group and `r` of 0.05 that is 3.5 times as many. With fewer than about 30 groups, simulate instead.
- **Drop-outs:** divide by the share you expect to keep. Losing 20% means recruiting 25% more.
- **Several main measures or versions:** each needs a stricter cut-off, so more units.
- **Uneven split:** a 90/10 split needs far more in total than 50/50.

## When there are not enough

- Use a measure that moves sooner or varies less.
- Adjust for how each unit behaved before the experiment. This often cuts the sample a lot.
- Compare each unit with itself, if the effect washes out between periods.
- Accept a larger smallest change, and say what will be missed.
- Do not run it. An experiment that cannot answer the question costs time and gives false comfort.

Do not work out the chance of success afterwards from the result you got: it only repeats the p-value. Give the range of changes the data still allows.
