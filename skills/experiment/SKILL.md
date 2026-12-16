---
name: experiment
description: >-
  Plan an experiment before the data exists, or judge whether a change caused a result when nothing was
  randomized: the decision, what to randomize, sample size, when to stop, and what could mislead.
  Usage: /experiment <the change and what you hope it does> | /experiment review <plan-or-data>
---

Design an experiment for: $ARGUMENTS

No argument: use the change or question the conversation is about. If there is none, ask what is being changed and what decision follows.

Examples:
- `/experiment`
- `/experiment does the new reminder email cut missed appointments`
- `/experiment we changed the pump setting in March, did it reduce energy use`
- `/experiment review docs/ab_plan.md`

This is a guide, not a script. It covers everything up to the analysis; `/stat-test` runs the test afterwards. `review` checks an existing plan or finished experiment against the same points.

## 1. Start from the decision

Write in one line each: what changes, for whom, what you will do if it works, if it does not, and if the answer is unclear. If every answer leads to the same action, there is no need for an experiment.

Then pick **one main measure** that decides it, and two or three measures that must not get worse. Write down how each is computed and over what period, before seeing any result.

## 2. Can you randomize?

- **Yes:** go to step 3.
- **No** (the change already happened, it covers everyone, or it would be unfair or unsafe): read `references/without-randomizing.md`. The answer will be weaker, and the report has to say so.

## 3. Choose what to randomize

Randomize the unit that receives the change and cannot leak it to others: the customer, not the visit; the clinic, not the patient, if staff apply it; the machine, not the reading. **That unit is your sample size.** Three machines with a million readings each is a sample of three. This is the most common mistake in experiments.

Ways to assign, keep groups alike, and deal with few units: `references/randomizing.md`.

## 4. Work out how many you need

Start from the smallest change that would alter the decision, not the one you hope for. Show the sample size for a range of effects, then turn it into time: "11 weeks at current traffic". If that is too long, say so now and offer the choices. See `references/sample-size.md`.

## 5. Fix when it stops

Set the end date or sample size in advance, and run whole weeks if behaviour differs by weekday. Looking early and stopping at a good result creates false wins. If early looks are needed, plan them: `references/early-looks.md`.

## 6. Say what could fool you

Name the likely ones and what you will do about each: groups not alike at the start, people switching groups, a novelty effect that fades, something else changing at the same time, missing outcomes in one group, and the two groups affecting each other.

## 7. Write it down, then run it

One page, dated before launch, in `docs/experiments/<name>.md` unless the project keeps these elsewhere: decision, measures, unit, assignment and its seed, sample size and the assumptions behind it, stop rule, the exact analysis, and which groups you will look at. Anything looked at later that is not on the page is an idea for the next experiment, not a finding.

Before the outcome, check that the groups have the sizes you planned and looked alike at the start. If not, the assignment is broken: stop and find out why.

## Definition of done

1. The action for "works", "does not work", and "unclear" is written, and they are not all the same.
2. There is one main measure, with its formula and time window.
3. The randomized unit is named, and the sample size counts that unit.
4. The smallest change worth acting on is stated with the reason for it.
5. Sample size is shown for at least three effect sizes and converted to calendar time.
6. The stop rule and any early looks are fixed before launch.
7. The assignment can be reproduced (method, seed, unit list).
8. If nothing was randomized, the main assumption is named, and at least one check that could have failed was run or planned.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun. In the reply, say in one line how many passed, and name only those that failed or could not be checked.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from the analysis / experiment track in `skills/ds-flow/references/stages.md`. Launching the experiment is the user's call.
