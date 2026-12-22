# ds-mode

Data science and data engineering work starts at `/ds-mode`. Say what you have and what you want; its index names the playbook that sets the order of work and the guide that picks the method. `/dot-mode` hands data, model, metric, and sensor tasks here, so you rarely start it yourself.

```text
/ds-mode alert on a pump before it fails, using vibration readings
/ds-mode did the new checkout flow change conversion
```

## What is in it

`skills/ds-mode/SKILL.md` holds the index. Its files go in `skills/ds-mode/references/`. Only `playbooks/` and the guide template exist today; the other folders are planned and are created with their first guide:

| Folder | Will hold | State |
|---|---|---|
| `playbooks/` | How to run a task: the ten data science playbooks below | Exists |
| `problems/` (planned) | Alerting, prognostics, reinforcement learning, recommenders, deep learning | No guide yet |
| `data/` (planned) | Text, images, audio, graphs, location | No guide yet |
| `stats/` (planned) | Distributions and intervals, process statistics, extreme values, experiment design and Bayesian optimization | No guide yet |
| `engineering/` (planned) | Signal processing, state estimation, control, physics-informed models, simulation, streaming and edge | No guide yet |

The seven project stages stay in `skills/ds-flow/references/stages.md`. Math sits inside the guide that uses it.

## Playbooks

| Playbook | Use it for |
|---|---|
| `ds-project` | An idea to test, or a goal that spans data, features, and a model |
| `data-prep` | Quality checks, the split, EDA, cleaning |
| `features` | Building features |
| `model-hillclimb` | Improving a model metric |
| `forecast` | Predicting values over time, including sensor data |
| `experiment` | Planning a test, or judging a change already made |
| `eval` | Building the harness that scores a model |
| `deploy` | Shipping a model |
| `monitor-drift` | Drift, or a score that moved after new data |
| `analysis-readout` | Turning data into a finding for readers |

## Coverage

| Area | State |
|---|---|
| A/B tests and changes already made | Linked: `/experiment` |
| Comparing models (significance) | Linked: `/stat-test` |
| Forecast backtests, sensor data with gaps | Linked: `/forecast` references |
| Calibration, missing values, validation splits, metric choice | Linked: existing references |
| Signal processing, process statistics, extreme values | No guide yet |
| Alerting, prognostics | No guide yet |
| State estimation, control and physics, simulation | No guide yet |
| Reinforcement learning | No guide yet |
| Streaming and edge, designed experiments, recommenders, text and LLM, deep learning, images, audio, graphs, location | No guide yet |

For an area with no guide, `/ds-mode` says so, uses the general playbooks and the nearest guide, and names the method it chose and why. It does not invent a guide.

## Adding a guide

Every guide has the headings in `skills/ds-mode/references/guide-template.md`: when to use it, baseline, models to try, how to split, metrics, traps, checks, dot skills to run, significance against the baseline, and the evidence it was tried on (dataset, result against the baseline, sources, date last checked). A comparison with a baseline reports the effect size, a confidence interval, and a test suited to the data; with too few failures to test, the guide says so.

Write the file, then move its row out of "no guide yet" in the index. `tests/test_ds_mode.py` fails when a guide lacks a heading, a row names a missing file, or a file is not in the index. Its sample problems check the index table only; no model is called.
