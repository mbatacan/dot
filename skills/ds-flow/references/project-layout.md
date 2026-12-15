# Project layout: one package per stage

Where each ds-flow stage's code lives, so "implement X for stage N" always means the same place. Scaffold new repos from this; `/clean repo` reports the gaps in older ones. Deployment (bundle, Docker, serving) is added per project with `/deploy`, not here. This file is the standard; a ready-made template repo is planned for the cornerstone repo.

The code has three layers, and imports only point down: scripts call the stage packages, and the stage packages use the schemas.

| Layer | Where | Holds |
|---|---|---|
| 3 Scripts | `scripts/` | One thin entry point per step: load the config, call one package function. |
| 2 Reusable code | `src/<pkg>/<stage>/` | Functions, and a class where there is state or a second caller. Takes validated objects; reads no files or env vars itself. |
| 1 Schemas | `src/<pkg>/schemas/`, `config.py` | Pydantic models: one for the config file, one per data contract (input row, prediction). |

No fourth layer: no base class for scripts, no registry, no plugin system.

```
project/
├── pyproject.toml          # uv; requires-python >=3.12; ruff, ty, pytest config
├── .pre-commit-config.yaml # ruff format, ruff check, ty check
├── docs/ml_spec.md        # stage 1: decision, metric, split, baseline
├── configs/                # base.yaml, dev.yaml, prod.yaml: values only
├── notebooks/              # exploration; imports from src
├── scripts/                # one thin entry point per runnable step
│   └── features.py  train.py  backtest.py  evaluate.py  predict.py  monitor.py
├── src/<pkg>/
│   ├── config.py           # Pydantic Config model; load_config(path) merges base + env yaml and validates
│   ├── log.py              # setup_logging(level) once per script; get_logger(__name__)
│   ├── tracking.py         # MLflow defaults: setup_mlflow(cfg), start_run(cfg, name)
│   ├── schemas/            # input and output data contracts (Pydantic row models)
│   ├── analysis/           # EDA helpers for notebooks; no script
│   ├── etl/                # stage 2
│   ├── features/           # stage 3: build.py, preprocess.py, selection.py
│   ├── training/           # stage 4
│   ├── evaluation/         # stage 5
│   ├── inference/          # stage 6
│   └── monitoring/         # stage 7
└── tests/                  # mirrors src/<pkg>/
```

| Stage | Package | Implement | Script | Check with |
|---|---|---|---|---|
| 1 Frame | `docs/ml_spec.md` | decision, metric, split, baseline | none | `/ds-ml-planning` |
| 2 Data | `etl/` | `load`, `validate` (against `schemas/`), `make_split` (train, test, folds; strategy and cutoffs from config) | `evaluate.py` and `train.py` call it | `/data-quality`, `/eda` |
| 3 Features | `features/` | `build_features` (row-level, no fitting), `make_preprocessor` (a Pipeline, fit on train only), optional `select_features` | `features.py` writes the feature table; train and predict call the same functions | `/feature-engineering`, `/ml-review` |
| 4 Model | `training/` | baselines, candidates, runs through `tracking.start_run` | `train.py` | `/model-dev`, `/mlflow-compare` |
| 5 Evaluate | `evaluation/` | `compute_metrics` (the one definition), `backtest` | `evaluate.py`, `backtest.py` | `/model-eval`, `/model-test` |
| 6 Deploy | `inference/` | load model, `predict`, registry | `predict.py` | `/deploy`, `/model-test` |
| 7 Operate | `monitoring/` | `drift`, `performance` (calls `compute_metrics` on matured labels) | `monitor.py` | `/drift-check`, `/model-eval` |

## Rules

1. **Scripts stay thin.** A script parses arguments, loads config, and calls one package function. Logic lives in `src/`, so notebooks and tests call the same code. A remote job runs the script with the package installed as a wheel.
2. **Config values live in `configs/` at the repo root; the loader lives in the package.** Scripts take `--config configs/prod.yaml`. Changing a threshold needs no wheel rebuild, and reviewers see the values.
3. **Imports flow forward only.** `config.py`, `log.py`, `tracking.py`, and `schemas/` are shared by every stage. A helper two stages need moves to the earlier stage. No `utils/` package.
4. **Metrics are defined once**, in `evaluation/metrics.py`. Evaluation, backtest, and monitoring call it, so their numbers compare.
5. **Config holds what differs between projects and environments**: split cutoffs, folds, thresholds, tables, paths, seed, log level, MLflow URI and experiment name. Code never branches on the environment.
6. **MLflow goes through `tracking.py`.** `setup_mlflow(cfg)` sets the tracking URI and experiment from the `mlflow:` block in config (`tracking_uri`, `experiment_name`, default `<pkg>/<project>`). `start_run(cfg, name)` opens a run tagged with seed, data version, git SHA, and config path, and logs the config as an artifact (`rules/ml.md`). No project calls `mlflow.start_run` directly. The git SHA comes from `git rev-parse`; where git is absent (remote jobs), the job passes `git_sha` in config, and a missing value raises.
7. **A stage a project does not use has no package.** The spec marks the stage `N/A — <reason>`.
8. **Tables are validated with the row model at the edge.** `etl.validate` runs `TypeAdapter(list[Row]).validate_python(df.to_dict("records"))` on what it loads, plus table checks a row model cannot make (key unique, row count). This costs about 2.5 seconds per million rows; on a table too big for pandas, validate a sample and put the rest in Delta constraints.
9. **Checks:** `uv run ruff format --check`, `ruff check`, `ty check`, `pytest`.
