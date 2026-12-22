---
name: ds-mode
description: >-
  Data science and data engineering entry point: an "I have X and want Y" index that names the playbook and
  the guide for the problem (forecasting, experiments, drift, features, deploy, alerting, prognostics, signals).
  /dot-mode hands data, model, metric, and sensor work here. Usage: /ds-mode <problem>
---

Work on this data science problem: $ARGUMENTS

No argument: the problem is the user's latest request in the conversation.

Examples:
- `/ds-mode`
- `/ds-mode alert on a pump before it fails, using vibration readings`
- `/ds-mode did the new checkout flow change conversion`

`/dot-mode` hands data, feature, model, metric, analysis, and sensor work to this index. Its triggers, principles, rules, autonomy, lessons, and reply format (`Playbooks:` line first) still apply: they are not repeated here. Docs: `docs/ds-mode.md`.

## How to use it

1. Find the row that matches what you have and what you want. More than one can fit: open them all, and let the playbook in the first set the order of work.
2. A playbook says how to run the task. A guide says which method to pick. Read both, then follow the playbook.
3. A row marked "no guide yet" has none. Say so, use `/dot-mode`'s general playbooks and the nearest guide above, and name the method you chose and why. Do not invent a guide.
4. Comparing anything with a baseline reports the effect size, a confidence interval, and a test suited to the data (`/stat-test`): paired across folds or runs, corrected for multiple comparisons, block resampling for time series. With too few failures to test, say that.

## Index

Run a task:

| I have | I want | Open |
|---|---|---|
| An idea to test, or a goal that spans data, features, and a model | to take it from question to result | `skills/ds-mode/references/playbooks/ds-project.md` |
| A table I do not trust yet | quality checks, a locked split, EDA, cleaning | `skills/ds-mode/references/playbooks/data-prep.md` |
| Clean data and a locked split | features that are known at prediction time | `skills/ds-mode/references/playbooks/features.md` |
| A trained model | to ship it | `skills/ds-mode/references/playbooks/deploy.md` |
| A deployed model, or a score that moved after new data | to know whether drift is the cause | `skills/ds-mode/references/playbooks/monitor-drift.md`, `skills/drift-check/references/detector-selection.md` |
| Numbers and a question | a finding other people can act on | `skills/ds-mode/references/playbooks/analysis-readout.md` |
| A value that changes over time, with gaps or stuck readings | a forecast | `skills/ds-mode/references/playbooks/forecast.md`, `skills/forecast/references/sensors.md` |
| A change already made, or one I could randomize | to know if it caused the result (A/B test) | `skills/ds-mode/references/playbooks/experiment.md`, `skills/experiment/SKILL.md`, `skills/experiment/references/without-randomizing.md` |
| A model and a metric I want higher | to improve it | `skills/ds-mode/references/playbooks/model-hillclimb.md`, `skills/model-dev/references/hillclimb.md` |
| A model and no way to score it | a harness that scores it | `skills/ds-mode/references/playbooks/eval.md` |

A question with an existing write-up (linked, not copied):

| I have | I want | Open |
|---|---|---|
| Two models with scores | to say one is better, with a test | `skills/stat-test/references/test-selection.md` |
| A forecast to test | a backtest on past dates | `skills/forecast/references/backtest.md` |
| Probabilities from a classifier | to know they can be trusted | `skills/model-eval/references/calibration.md` |
| Columns with missing values | a treatment for each | `skills/feature-engineering/references/missing-values.md` |
| A new project, or a live score below the offline score | a validation split that matches use | `skills/ds-ml-planning/references/validation.md` |
| A model and a number to report | the right metric and its caveats | `skills/model-eval/references/metric-checklist.md` |
| Many runs in MLflow | which one to keep | `skills/mlflow-compare/SKILL.md` |
| A tabular problem and no idea what to try | model families to try first | `skills/model-toolbelt/SKILL.md` |
| A model that gave an answer | why, in words a stakeholder can use | `skills/explain-model/SKILL.md` |

A guide to write:

| I have | I want | Open |
|---|---|---|
| A method that worked on a real problem | to add it as a guide | `skills/ds-mode/references/guide-template.md` |

Areas to come (listed so the gap is visible; each file appears only when written and tried):

| I have | I want | Open |
|---|---|---|
| Sensor readings and known failures | an alert before the next failure | no guide yet (`skills/ds-mode/references/problems/alerting.md`) |
| Run-to-failure data, or equipment that wears | remaining useful life and when to service | no guide yet (`skills/ds-mode/references/problems/prognostics.md`) |
| Raw waveforms: vibration, current, audio-rate signals | filtering, spectra, an envelope | no guide yet (`skills/ds-mode/references/engineering/signal-processing.md`) |
| A production process measured over time | control charts, capability, measurement checks | no guide yet (`skills/ds-mode/references/stats/process-statistics.md`) |
| Rare extreme events | the size of the worst case in a given period | no guide yet (`skills/ds-mode/references/stats/extreme-values.md`) |
| Noisy sensors and a hidden state | a Kalman or particle filter, sensor fusion | no guide yet (`skills/ds-mode/references/engineering/state-estimation.md`) |
| A plant or machine to control | system identification, PID, model predictive control | no guide yet (`skills/ds-mode/references/engineering/control.md`) |
| Known physics and some data | a physics-informed or hybrid model | no guide yet (`skills/ds-mode/references/engineering/physics-informed.md`) |
| A system I cannot test on live equipment | a simulator, synthetic fault data, a check against real data | no guide yet (`skills/ds-mode/references/engineering/simulation.md`) |
| A sequence of decisions with feedback | to know if reinforcement learning fits | no guide yet (`skills/ds-mode/references/problems/reinforcement-learning.md`) |
| A stream or an edge device | a model that runs there | no guide yet (`skills/ds-mode/references/engineering/streaming-and-edge.md`) |
| A measurement and its spread | distributions and intervals | no guide yet (`skills/ds-mode/references/stats/distributions-and-intervals.md`) |
| A few costly trials | a designed experiment or Bayesian optimization | no guide yet (`skills/ds-mode/references/stats/doe-and-bayesian.md`) |
| Users and items | a recommender | no guide yet (`skills/ds-mode/references/problems/recommenders.md`) |
| Free text, or an LLM task | a text or LLM method | no guide yet (`skills/ds-mode/references/data/text.md`) |
| Images, audio, graphs, or locations | a method for that kind of data | no guide yet (`skills/ds-mode/references/data/images.md`, `skills/ds-mode/references/data/audio.md`, `skills/ds-mode/references/data/graphs.md`, `skills/ds-mode/references/data/location.md`) |
| Tabular data and a deep network in mind | to know if deep learning beats trees | no guide yet (`skills/ds-mode/references/problems/deep-learning.md`) |

## Adding a guide

Copy the headings from `skills/ds-mode/references/guide-template.md` into `skills/ds-mode/references/<problems|data|stats|engineering>/<name>.md`, fill each from a real run, then move its row above out of "no guide yet". `tests/test_ds_mode.py` fails if a guide lacks a heading, a row names a missing file, or a file is not in this index.
