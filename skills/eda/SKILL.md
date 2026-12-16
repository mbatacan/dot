---
name: eda
description: >-
  Explore a dataset to answer a question: what one row is, what drives the target, what looks wrong, and
  what to do next. A guide to what to look for; you choose the method. Usage: /eda <path>
  [target=<column>]
---

Explore: $ARGUMENTS

No argument: explore the dataset the conversation is about, else the data path in `docs/ml_spec.md` (the training split once a split exists), with the spec's target. If neither names one file, ask for the path.

Examples:
- `/eda`
- `/eda data/train.parquet`
- `/eda data/train.parquet target=churned`

The first token is the file or table; `target=<col>` names the target.

This is a guide, not a script. Write whatever code the data calls for, and let each finding pick the next look. Two datasets should not get the same analysis.

## Start from the question

Say in one line what decision this feeds (a model, a report, whether the data is usable) and what one row is. If you cannot say what one row is, finding out is the first task. Then write down three things you expect to see, so a surprise is visible.

Once a split exists, explore the training split only. Full data is fine for schema, nulls, and grain, which do not drive modelling choices.

## What to look for

Cover each of these, as deep as this data deserves:

- **Shape of the data:** types, nulls, duplicates, constant columns, numbers or dates stored as text, codes standing in for missing (-1, 999, "unknown").
- **Each column that matters:** spread, skew, spikes, impossible values. Plot it: a summary table hides two peaks and a pile-up at a limit.
- **The target:** balance or spread, outliers, how it was recorded, and whether it changed definition over time.
- **What moves the target:** plot the strongest relationships. Correlation misses curves, thresholds, and effects that flip between groups.
- **Too good to be true:** a column that nearly determines the target (an absolute correlation around 0.95 or more is a common alarm) is a leak until you know when it gets written.
- **Structure:** repeated customers, time order, sites, batches. This decides the split, so say which split it calls for.
- **What is missing, and why:** nulls that follow the target or a group are information, not noise.

On a large table, sample for plots but count nulls and duplicates on all rows: a sample hides duplicates.

## Follow what you find

Take the two or three findings that could change the decision and go one level deeper: which rows, since when, in which group, and what would explain it. Use `/stat-test` when a difference has to be shown to be real.

## Report

Lead with what was learned and what it changes, not with a tour of the columns. Give each finding its number and its plot. Save the plots and the analysis code where the project keeps them, or in `reports/eda/`, and link them; a temporary folder loses them. Then say what you did not look at.

## Definition of done

1. One row of the data is described in a sentence, and a check for duplicates on all rows backs it.
2. Every column is accounted for: used, noted as a problem, or named as not examined.
3. Nulls, constant columns, and numbers stored as text are each reported, or reported as none found.
4. If there is a target, its distribution and its strongest relationships are plotted, and every near-perfect one is explained or flagged as a possible leak.
5. Each finding says what to do about it.
6. The rows used (training split, full data, or sample) are stated.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun. In the reply, say in one line how many passed, and name only those that failed or could not be checked.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 2 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
