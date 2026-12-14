---
name: ds-flow
description: >-
  Guided flow through a data science / ML project: reads the project's end-to-end spec
  (docs/ml_spec.md), checks the current stage's exit checkpoint, and names the next skills or
  agents to run. Usage: /ds-flow [status | <stage 1-7>]
---

Report where the project stands and what to do next: $ARGUMENTS

No argument: same as `status`.

Examples:
- `/ds-flow`
- `/ds-flow status`
- `/ds-flow 3`

The first token is optional. `status` means work out the current stage from the spec; a number 1-7 means report on that stage instead.

The stages, the skills for each, and the loop-back triggers are in `references/stages.md`. The spec format and every stage's checkpoint are in `references/spec-template.md`. Don't restate them here.

## Step 1: Find the spec

Look for `docs/ml_spec.md` in the project root. If it is missing, the project is at stage 1: recommend `/ds-ml-planning <problem>` (it creates the spec) and stop.

## Step 2: Read the state

Read the stage tracker and the checkpoint list of the current stage (the first stage not marked `done`, or the stage the user named). Do a cheap check of the evidence each ticked item links to: the file exists, the run ID is recorded. Don't re-run heavy scripts.

## Step 3: Report

- The current stage and its checkpoint items still open.
- Any ticked item whose evidence is missing, listed as "unverified".
- The next 1-3 skills or agents from `references/stages.md`, each with its exact invocation.
- A loop-back, if the spec or recent findings match a trigger in `stages.md`.

## Step 4: Update the spec

Tick a checkpoint only when there is evidence for it; mark one that does not apply `N/A — <reason>`. Update the stage tracker and add a dated line to the decisions log for any stage change. Never tick an item without evidence.

## Settle facts by experiment

When the open question is something a run can observe (which encoder, whether a feature helps, which split behaves), run a small scratch experiment and report the result instead of asking. Ask the user only for business or preference calls: which metric, what an error costs, what counts as done. For long or unattended work, keep `references/decision-log.md`.

## Step 5: Offer the next step

Offer to run the first suggested skill. Don't run it automatically.
