# Assigning units to groups

| Situation | Do this |
|---|---|
| Many independent units | Assign at random. With users, hash the id with the experiment's name, so the same user always gets the same version |
| Few units, or arriving over time | Shuffle within small blocks (for example 2 and 2 in every 4), so groups stay even |
| One factor matters a lot (site, machine type) | Randomize separately inside each level of it |
| The change applies to a whole group (clinic, class, line) | Randomize whole groups. The group is the sample |
| Units affect each other (marketplace, shared equipment) | Randomize by region or by time period, switching back and forth |
| Each unit can try both | Both, in random order, with a gap long enough for the first to wear off |
| Several factors at once | Test every combination (2 settings of 3 factors is 8 runs). It shows when factors only work together, which one at a time cannot |

Use a seed, save the list, and keep the people running it from choosing.

## Things that line up by accident

If all the new-setting runs happen on Monday, you are testing Monday. For every factor you can name (day, shift, operator, batch, device), either balance it across groups or randomize across it, and record it.

## Checks

- **Before launch:** run the assignment on past data with no change. The groups should differ about as often as chance allows.
- **On day one:** group sizes match the plan. With a 50/50 plan and many users, even 50.8/49.2 can mean something is broken. Test it with a chi-square test and a strict cut-off (0.001).
- **At the end:** analyse every unit in the group it was assigned to, even if it never used the change. Dropping those units undoes the randomizing.
