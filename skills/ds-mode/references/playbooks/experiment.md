# Experiment

Finding out whether a change causes a result. Comparing two models offline is `skills/dot-mode/references/playbooks/spike.md`, not this.

1. `/experiment <change>`: the decision, the one main measure, and whether it can be randomized.
2. Not randomized: follow `skills/experiment/references/without-randomizing.md`, then go to step 5.
3. Get the starting rate and spread from the project's own recent data, and size it. Show the sample and the time it takes; stop here if it is not worth running.
4. Write the one-page plan and have the user agree it. Launching is their call. Run the assignment on past data first.
5. Analyse as written with `/stat-test`: group sizes first, then the main measure with its range, then the measures that must not get worse.
6. `/ds-tech-review` on the conclusion, then `analysis-readout.md`.

Check: the plan is dated before the result, the analysis matches it, and every extra look is labelled as an idea, not a finding.
