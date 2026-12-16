---
name: dot-mode
description: >-
  Work mode for one real task: picks the playbook (bug fix, feature, refactor, data prep, features, model,
  forecast, experiment, evaluation, deploy, analysis, and more), brings in the skills it needs, and sets how
  much to check. Start it yourself when the user asks to build, fix, refactor, analyze, model, forecast,
  compare, review a result, or plan work that takes several steps, even if they do not name it. Not for a
  question that one look answers, a small edit, a one-command job, a task the user gave to another skill, or
  inside a subagent. Usage: /dot-mode <task>
---

Do this task in dot-mode: $ARGUMENTS

No argument: the task is the user's latest request in the conversation.

Examples:
- `/dot-mode`
- `/dot-mode fix the flaky drift test`
- `/dot-mode does target encoding beat one-hot on the churn model`

This routes one task, including a question like "where is this ML project and what is next": `ds-project.md` calls `/ds-flow` for you. Several tasks at once go to `/huddle`; the docs are `docs/dot-mode.md`.

## 1. Pick the playbook

A task can match several rows. Read every matching file in `references/playbooks/`, and follow them with the primary one setting the order of work. If none fits, say so and proceed with the global rules.

First ask: is this a question that only wants to know how something is computed or shaped, with nothing to change or decide? That is `investigation.md`, even about data or a model. Otherwise, does the task work on data, features, a model, a metric, or an analysis? If it does, the primary playbook comes from the data science table. General playbooks (`spike.md`, `investigation.md`, `bug-fix.md`, `multi-phase-plan.md` and the rest) are then used alongside it, as many as fit, never as the replacement.

### Data science

| The task is... | Playbook |
|---|---|
| An idea to test or a goal that spans stages (data, features, model), or a project end to end | `ds-project.md` |
| Preparing data: quality, split, EDA, cleaning | `data-prep.md` |
| Building features | `features.md` |
| Shipping a model | `deploy.md` |
| Watching a deployed model or data for drift, or a score that changed after new data | `monitor-drift.md` |
| Turning data into a finding for readers | `analysis-readout.md` |
| Predicting a value over time, or sensor data with gaps | `forecast.md` |
| Finding out whether a change causes a result: an A/B test, or a change already made | `experiment.md` |
| Improving a model metric | `model-hillclimb.md` |
| Building the harness that scores a model | `eval.md` |

### Any task

| The task is... | Playbook |
|---|---|
| A repo you have not worked in | `new-repo.md` |
| A question about how or why code or a system is the way it is | `investigation.md` |
| Something broken | `bug-fix.md` |
| New behaviour | `feature.md` |
| Same behaviour, different structure | `refactor.md` |
| An empirical question (which encoder, does it help) | `spike.md` |
| Unattended work | `long-run.md` |
| Handing work to a subagent or a background run | `delegation.md` |
| Work that needs phases, each with a check | `multi-phase-plan.md` |
| A task with no clear shape, or one a smaller model will carry out | `fable-playbook.md` (plan, split, self-check), then the playbook that fits |
| A design fork a sketch can settle | `prototype.md` |
| Something is slow | `perf-issue.md` |
| Getting a change ready to open as a PR or MR | `opening-a-pr.md` |
| Landing a PR or a stack | `shipping.md` |
| Returning to work you did not just do | `session-pickup.md` |
| Stopping mid-task | `pause-safely.md` |

## 2. Reach for these when the trigger fires

| Trigger | Use |
|---|---|
| Several features, or steps that need their own sessions | `/huddle` (suggest it; the user runs it) |
| Changing code you do not know | `/how` |
| A plan or design with open decisions | `/lock-in` |
| Questions only an owner or expert can answer | `/tap-in` |
| Removing or rewriting something with unclear purpose | `/why` |
| About to ship a change to shared code | `/blast-radius` |
| Any DS/ML project work (data, features, model, deploy) | `/ds-flow status`, then `references/playbooks/ds-project.md` |
| Checking drift or choosing a drift detector | `skills/drift-check/references/detector-selection.md` |
| Reporting a model or metric number | `skills/model-eval/references/metric-checklist.md` |
| Choosing a validation split, or a live score below the offline one | `skills/ds-ml-planning/references/validation.md` |
| Someone asks why a model gave an answer, or a model goes to stakeholders | `/explain-model` |
| Sensor or time data with dropouts, stuck values, or odd codes | `skills/forecast/references/sensors.md` |
| A claim that something caused a result | `/experiment review` |
| Claiming one model beats another | `/stat-test models` |
| Choosing which run to keep | `/mlflow-compare` |
| A notebook or report whose conclusion others will act on | `/ds-tech-review` |
| Feature set changed, or a score looks too good | `/feature-engineering` |
| Calling a pipeline or deploy done | `skills/deploy/references/verify-artifact.md` |
| Long or unattended run | `skills/ds-flow/references/decision-log.md` |
| Diff feels heavy, dead or bad code, or before a PR | `/clean code` |
| Prose for other people (docs, PR text, notebook write-up) | `/clean prose` |
| A doc describes code that changed | `/docs drift` |
| Cutting a version | `/release` |
| An older repo that needs to meet these rules | `/clean repo` |
| Writing the PR | `/pr-description` |
| The same job done a third time | `/capture` |
| A session with corrections worth keeping | `/dream session` |

## 3. Principles

A principle never replaces a playbook. Read the file in `references/principles/` before applying one. In the reply, name each principle that changed a decision and the decision. The user can steer by name ("use subtract before you add").

**Core**
- `subtract-before-you-add`: sequencing an addition or rewrite. Remove dead weight first.
- `smallest-change`: sizing a diff or tempted to add a layer or option.
- `attack-the-premise`: two fixes failed the same way.
- `build-the-lever`: a repeated or large job. Write the script that does or proves it.

**Architecture**
- `model-the-data`: before writing logic. State the grain, key, and what is known at prediction time.
- `boundary-discipline`: wiring validation or error handling. Check at the edge, trust inside.
- `make-it-idempotent`: a job that may rerun or retry.

**Verification**
- `prove-it-works`: before saying done. Check the real artifact.
- `fix-root-causes`: debugging. Reproduce first, then find the cause.
- `explain-the-number`: before trusting or reporting a metric, speedup, or timing.
- `test-behavior`: writing or keeping a test.
- `verifiable-units`: multi-step work, and how to stack commits and PRs.
- `match-oversight-to-risk`: deciding how much checking or approval a step needs.

**Meta**
- `encode-lessons-in-structure`: writing the same instruction twice. Make it a check instead.

## 4. Rules

The standards are in `rules/*.md` and the global `CLAUDE.md`; they are not repeated here. When a rule changed a decision, name it in the reply.

## 5. Autonomy

Edits happen in a worktree off the repo you were opened in (`rules/git.md`). Proceed on reversible work without asking (`match-oversight-to-risk`). Pause before anything irreversible or outward-facing: force-push, deploys, deleting data, messages to other people. Settle observable questions with a scratch run; ask the user only about business or preference calls. Work in the scratchpad or on your own branch needs no approval, and a spike may use workarounds if the reply names them. Edits to the user's tracked files from `/clean` and `/release` still go through propose, then apply.

## 6. Note lessons

When the task ends, ask whether it taught something the next session should know:

- the user corrected you, or rejected an approach
- the same thing failed twice for the same reason
- a playbook, skill, or rule was wrong, missing a step, or in the way
- the user approved an approach that no skill or rule describes

Most tasks teach nothing; then write nothing. Otherwise add one line each, three at most, to the end of `~/.dream/inbox.md` (create it if needed):

```text
<date> | <project> | <what happened> -> <what should change> | <file:line, or what the user said in a few words>
```

Only add lines, never rewrite the file, and leave out secrets. Do not edit a skill, rule, or memory because of a lesson: `/dream` checks the notes and the user decides. A worker with a report to write puts these in its `Lessons` line instead. If the file cannot be written, put the lines in the reply.

## 7. Reply

Open with `Playbooks: <primary>, <every other one you read>`, for example `Playbooks: monitor-drift, investigation`. Then the outcome, the evidence (commands run, numbers, `file:line`). Then what was not verified, and each lesson noted, in one line.
