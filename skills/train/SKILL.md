---
name: train
description: >-
  Run a training job properly: check it is worth starting, watch it, and report what the run shows about
  the model. Usage: /train <script-or-config> [args...]
---

Train: $ARGUMENTS

No argument: use the repo's training entry point (`scripts/train*.py`, a train job in `databricks.yml`, or the command in `docs/ml_spec.md`) with its default config. If there are several, ask which.

Examples:
- `/train`
- `/train scripts/train.py`
- `/train configs/xgb.yaml`

The first token is a script, a config file, or a name; the rest is passed on.

## Before starting

Find how this project trains (its README, `docs/ml_spec.md`, a Makefile, or `scripts/`) and run it that way. A config file goes to the script that reads it.

A wasted run costs more than a look. Check what could waste this one:

- The data it reads exists and is the version you think it is.
- The split, the seed, and the metric are set, and the test set is not being scored.
- The run will be recorded: where the tracking goes, with params, data version, and git SHA.
- For a long run, a tiny version (a few rows, one epoch) finishes first.

Say what result you expect and what would surprise you, such as the baseline score.

## While it runs

Keep the full log in a file. Run a long job in the background and look at it when something should have changed. Silence is not failure: check that the process is alive and using CPU or GPU before calling it stuck. Stop early when the loss is NaN, flat from the start, or the job is reading the wrong data, and say why.

## Read the result

Take the numbers from the tracking record or the metrics file, and from the log only if there is neither. Then say what they mean:

- Against the baseline and the last good run, on the same split.
- Training against validation: a wide gap is overfitting, and both poor is underfitting.
- Curves: still improving at the end, or best long before it.
- Spread across folds or seeds. A gain smaller than that is a tie.
- Too good (AUC above 0.99, say): look for a leak before celebrating.
- Warnings in the log, which often explain the score.

## Report

Lead with the score against the baseline and whether to keep the run. Then the run's tracking link, where the model is saved and its size, how long it took, anything odd in the log, and one next step. A saved model stays out of git.

## Definition of done

1. The command, its exit status, and the log's path are given.
2. The reported score is traced to the tracking record or the metrics file.
3. It is compared with a baseline on the same split, or the report says there is none.
4. Seed, params, data version, and git SHA are recorded with the run, or the missing ones are named.
5. The saved model exists at the stated path and is not staged in git.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun. In the reply, say in one line how many passed, and name only those that failed or could not be checked.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 4 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
