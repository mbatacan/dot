# Did it work, when nothing was randomized?

You need a believable answer to "what would have happened without the change?". Each method builds that answer differently, and rests on one main assumption you cannot fully prove.

| What you have | Method | Rests on |
|---|---|---|
| Some units changed, similar ones did not, both seen before and after | Difference in differences | Both would have moved in parallel without the change |
| One unit changed, many others did not | Synthetic control: a weighted mix of the others that tracked it beforehand | The mix keeps tracking it, and the others were not affected |
| One series, a clear start date, no comparison | Interrupted time series: forecast from before, compare with after | Nothing else changed at that time |
| The change applied above a cut-off (score, age, size) | Regression discontinuity: compare just above with just below | Nobody could steer themselves across the cut-off |
| Changed and unchanged units differ in ways you measured | Matching or weighting on those | Nothing important went unmeasured. The weakest of the five |

The [CausalPy](https://github.com/pymc-labs/CausalPy) library covers the first four with ranges. Check which PyMC version it needs before adding it to a project. Plain regression is fine for a first look.

## Before any numbers

Draw what causes what: the change, the result, and everything that could affect both. Adjust for things that came **before** the change and affect both. Never adjust for something the change itself caused, as that hides or invents effects.

Ask why these units got the change, and why then. If it was brought in because things were going badly, part of the improvement would have happened anyway.

## Try to break it

Run at least two. An honest one could have failed:

- **Fake date:** pretend the change came earlier, using only earlier data. There should be no effect.
- **Fake unit:** pretend an unchanged unit was the one changed. Yours should stand out.
- **Unaffected measure:** something the change cannot touch should not move.
- **Leave one out:** drop each comparison unit in turn. The answer should hold.
- **Before the change:** plot both groups. If they were already drifting apart, the parallel assumption is gone.

For a time series, include the trend and season, and allow for neighbouring readings being alike, or the ranges will be too narrow. For sensor data, check that the sensor was not replaced at the same time.

## Say it honestly

Give the effect with its range, the one assumption it rests on, which checks could have broken it, and what would change your mind. Write "consistent with the change causing a 4% drop" unless the units were randomized. If it matters, suggest a small randomized test to confirm.
