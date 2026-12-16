# Looking before the end

Each look at a running experiment is another chance to be fooled by luck. Checking daily and stopping the first time p is below 0.05 gives far more than 5% false wins.

| You want | Do this |
|---|---|
| The simplest safe option | One look, at the planned end |
| To stop for harm | Watch the safety measures from day one, with a strict line agreed in advance |
| A few planned looks | Fix how many and when, with stricter cut-offs early (O'Brien-Fleming keeps the final one close to 5%). Needs a slightly larger maximum sample |
| To look whenever you like | A method built for it (always-valid p-values or confidence sequences). Costs some speed |
| To give up early | Agree a point at which success has become unlikely |

Work out the cut-offs with a proper tool (`gsDesign` or `rpact` in R), or simulate the whole plan with no real change and confirm it finds one only about 5% of the time.

Looking at data quality and group sizes is always fine. Looking at the result, then adding time because it is "nearly there", is not.

An effect that stopped an experiment early is probably overstated. Say so when reporting it.
