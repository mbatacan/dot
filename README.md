# dot

## What problem do you have?

Run `/ds-mode <problem>`, or just describe it to `/dot-mode`. The index in `skills/ds-mode/SKILL.md` goes from "I have X and want Y" to the playbook and guide to open. Where there is no guide yet, it says so.

| Area | State |
|---|---|
| A/B tests, comparing models, forecasting and sensor gaps, calibration, missing values, validation splits | Playbook or guide exists (linked from the index) |
| Drift, features, deploy, data prep, model improvement, readouts | Playbook exists |
| Signal processing, process statistics, extreme values | No guide yet |
| Alerting, prognostics (remaining useful life) | No guide yet |
| State estimation, control and physics, simulation | No guide yet |
| Reinforcement learning | No guide yet |
| Streaming and edge, designed experiments, recommenders, text and LLM, deep learning, images, audio, graphs, location | No guide yet |

Details: [docs/ds-mode.md](docs/ds-mode.md).

---

Personal dotfiles. The main thing here is the `ds-lifecycle` Claude Code plugin — skills, agents, and hooks covering the full data science lifecycle: data engineering, EDA, feature engineering, cleaning, model development/testing/evaluation, deployment, ML architecture, and DS-specific code and technical review. Other tool configs (currently just vim) live alongside it in their own top-level folder — see "Other dotfiles" below.

Stack assumption throughout: pandas, scikit-learn, XGBoost/LightGBM, PyTorch/Lightning, MLflow, Databricks (PySpark/Delta). Tooling: `uv`, `ruff`, `ty`.

---

---

## Using it

Describe the task to `/dot-mode`: it picks the playbook, brings in the skills that playbook needs, and checks the result before saying done. Every skill can still be run by hand (`/eda data/train.parquet target=churn`). Four entry points cover most work:

| You want | Run |
|---|---|
| To do one task the right way (data, features, a model, a bug, a feature, a PR) | `/dot-mode <task>` |
| Several tasks, or a big one, run by workers in their own worktrees | `/huddle <tasks>` |
| A weekly update, or one project's update for a manager | `/project-update`, `/project-update <project>` |
| A job you repeat turned into a runnable playbook | `/capture <job>` |
| Lessons from recent sessions proposed as edits to skills, rules, and memory | `/dream`, then `/dream review` |

How routing works, every playbook, and how `/huddle` runs several tasks: [docs/dot-mode.md](docs/dot-mode.md).

### First time in a repo

Nothing to install per repo: the plugin and rules are global. Open Claude Code in the repo (run `/reload-plugins` if it was already open) and run `/dot-mode` with your task. On an ML project it reads `docs/ml_spec.md` through `/ds-flow`, or says there is none and starts `/ds-ml-planning`. Skill scripts run through `uv run --project`, so they never touch the repo's environment.

### A typical ML project

Each stage ends in a check; `/dot-mode` follows them in order, and `/ds-flow` shows which stage you are in. Stages 2, 4, 6 and 7 have a human gate (lock the test set, read it once, deploy, retrain or promote): nothing crosses those without you.

| Stage | Run |
|---|---|
| 1 Frame | `/ds-ml-planning <problem>` writes `docs/ml_spec.md`; `/experiment` when the question is whether a change works; `ml-planner` agent for a read-only draft |
| 2 Data | `/data-quality`, then lock the split, then `/eda`, `/stat-test`, `/data-clean` (train split only) |
| 3 Features | `/feature-engineering <path> target=<col>` |
| 4 Model | `/model-dev` (`/forecast` for values over time and sensor data), `/train`, `/mlflow-compare`, `/stat-test models` before calling a winner |
| 5 Evaluate | `/model-eval <predictions> slice=<col>`, `/model-test`, `/ml-review`, `/explain-model` for stakeholders, `/ds-tech-review` for reports |
| 6 Deploy | `/ml-architect`, `/deploy` (Databricks) or `/k8s-deploy`, then `deploy-check` agent |
| 7 Operate | `/drift-check`, `/model-eval` on the recent window, `experiment-analyst` agent to decide retrain or not |

Stage details and when to loop back are in `skills/ds-flow/references/stages.md`.

After each stage skill finishes, its reply ends with `Next: <invocation>` taken from that stage in `stages.md`, so you don't have to remember the order (`/ds-flow` shows the whole picture).

### Where project state lives

| Question | Where |
|---|---|
| Which stage is the project in, what is next | `docs/ml_spec.md` (stage tracker, checkpoints), read by `/ds-flow` |
| What was tried, kept, or reverted | The decision log: dated rows in the spec, or a TSV per `decision-log.md`. `/dream` turns reverted rows into "do not retry" notes |
| What I left half-done | `pause-safely` writes a handoff; `/ketchup` and `session-pickup` read it back |
| What shipped | `CHANGELOG.md` Unreleased and the PRs |

### Working rules the skills share

- **Definition of done.** The key skills end with 5 to 10 checks with evidence. Run them, fix, rerun, then report pass or fail per check and what was not verified. More than two failures on the first pass means the process is wrong, not the output.
- **Delegation.** To hand work to a subagent, `/dot-mode delegate <task>` follows `delegation.md`: write a brief (goal, scope, definition of done, stop rule), use the narrowest agent, and re-check one claim from its report before relaying it. Every agent report ends with Evidence and Not verified.
- **Reports say what they rest on.** `/model-eval` ends with a Caveats section (inferred task, positive class, skipped calibration, slices under 30 rows). Read it before trusting a number; pass `--task` when the guess is wrong.
- **Reviewers run in parallel** after ML or data changes: `ml-reviewer`, `security-reviewer`, and `sql-reviewer` when SQL changed.
- **Long or unattended runs** keep a decision log (`skills/ds-flow/references/decision-log.md`).

### Capturing a repeated job

`/capture weekly churn readout` interviews you one question at a time (at least eight), then writes `~/.claude/skills/<job>/SKILL.md` with steps, decisions, edge cases, and a Definition of done. `/capture save <file> <job>` keeps a reusable script or template in the job's `files/`. These stay on your machine and never land in this repo. To make one repo-specific, answer "repo" at the last question; to share one, promote it by hand per `docs/extending.md`.

The full skill and agent inventory is in `STRUCTURE.md`; the map of how they connect is `docs/skills-map.md`.

---

## Set it up

Give your coding agent the prompt in [SETUP.md](SETUP.md). It reads the repo, maps the skills, agents, and rules onto its own format, and asks before changing anything outside the clone.

For Claude Code and Codex, `./install.sh` from the clone does it directly. It links rather than copies, backs up what it replaces, and `./install.sh --restore` undoes it. `DOT_PROFILE=work` adds `claude/work.md` (parallel reviewers) to the Codex instructions.

---

## How skills work

Each skill is a directory with a `SKILL.md` (frontmatter + instructions) and a `references/` folder with longer checklists loaded on demand. Most skills are guidance for the agent. A `scripts/` folder exists only where a computation (statistics, a metrics report) should be exact and testable.

```
skills/<name>/
├── SKILL.md
├── scripts/*.py       # optional — computation only (stats, reports)
└── references/*.md    # optional — long checklists
```

When you type `/eda data/train.parquet target=churn`, Claude reads `skills/eda/SKILL.md`, substitutes `$ARGUMENTS`, and follows it: what to look for, the traps, and what done means. Claude picks the method. A few skills also carry a script for maths that is easy to get wrong (`/stat-test`, `/drift-check`, `/model-eval`).

See `STRUCTURE.md` for the current skill and agent inventory (regenerate with `/index`). To add a skill, agent, rule, playbook, or a work-only branch, see `docs/extending.md`.

## Adding a new skill

1. Create `skills/<name>/SKILL.md`. Keep it thin — parse args, say what to look at, describe the output.
2. Only if it needs an exact computation (not a judgment), put it in `skills/<name>/scripts/*.py` with type hints and tests in `tests/`.
3. If it needs a long checklist, put it in `skills/<name>/references/*.md` and point to it from SKILL.md.
4. Run `/index` to regenerate `STRUCTURE.md`.

## Working on this repo

`uv run pytest` runs the tests. A commit hook runs a secret scan, format, lint, types, and tests.

---

## Other dotfiles

`vim/.vimrc` is kept here too; `install.sh` links it. It is unrelated to the skills.
