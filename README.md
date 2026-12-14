# dot

Personal dotfiles. The main thing here is the `ds-lifecycle` Claude Code plugin — skills, agents, and hooks covering the full data science lifecycle: data engineering, EDA, feature engineering, cleaning, model development/testing/evaluation, deployment, ML architecture, and DS-specific code and technical review. Other tool configs (currently just vim) live alongside it in their own top-level folder — see "Other dotfiles" below.

Stack assumption throughout: pandas, scikit-learn, XGBoost/LightGBM, PyTorch/Lightning, MLflow, Databricks (PySpark/Delta). Tooling: `uv`, `ruff`, `ty`.

---

## Using it

Type a skill as a slash command (`/eda data/train.parquet target=churn`) or just describe the task; Claude loads the matching skill or agent. Three entry points cover most work:

| You want | Run |
|---|---|
| To know where an ML project is and what is next | `/ds-flow` (reads `docs/ml_spec.md`, names the next skills) |
| To do one task the right way (bug, feature, spike, hillclimb, PR) | `/dot-mode <task>` (picks a playbook and principles) |
| A job you repeat turned into a runnable playbook | `/capture <job>` |

### First time in a repo

Nothing to install per repo: the plugin and rules are global. Open Claude Code in the repo (run `/reload-plugins` if it was already open) and run `/ds-flow`. It reads `docs/ml_spec.md`, or says there is none and points to `/ds-ml-planning`. Skill scripts run through `uv run --project`, so they never touch the repo's environment.

### A typical ML project

Each stage ends in a check; `/ds-flow` tells you which stage you are in. Stages 2, 4, 6 and 7 have a human gate (lock the test set, read it once, deploy, retrain or promote): nothing crosses those without you.

| Stage | Run |
|---|---|
| 1 Frame | `/ds-ml-planning <problem>` writes `docs/ml_spec.md`; `ml-planner` agent for a read-only draft |
| 2 Data | `/data-quality`, then lock the split, then `/eda`, `/stat-test`, `/data-clean` (train split only) |
| 3 Features | `/feature-engineering <path> target=<col>` |
| 4 Model | `/model-dev`, `/train`, `/mlflow-compare`, `/stat-test models` before calling a winner |
| 5 Evaluate | `/model-eval <predictions> slice=<col>`, `/model-test`, `/ml-review`, `/ds-tech-review` for reports |
| 6 Deploy | `/ml-architect`, `/deploy` (Databricks) or `/k8s-deploy`, then `deploy-check` agent |
| 7 Operate | `/drift-check`, `/model-eval` on the recent window, `experiment-analyst` agent to decide retrain or not |

Stage details and when to loop back are in `skills/ds-flow/references/stages.md`.

After each stage skill finishes, its reply ends with `Next: <invocation>` taken from that stage in `stages.md`, so you don't have to remember the order (`/ds-flow` shows the whole picture).

### Where project state lives

| Question | Where |
|---|---|
| Which stage is the project in, what is next | `docs/ml_spec.md` (stage tracker, checkpoints), read by `/ds-flow` |
| What was tried, kept, or reverted | The decision log: dated rows in the spec, or a TSV per `decision-log.md`. `/reflect` turns reverted rows into "do not retry" notes |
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

## New workstation

```bash
git clone https://github.com/mbatacan/dot.git ~/git/dot && cd ~/git/dot
./install.sh
```

`install.sh` is idempotent and never deletes: anything already in place is moved to `~/.dot-backups/<timestamp>/` (same path layout) and replaced by a symlink into this repo. `./install.sh --restore` removes the links and puts the latest backup of each target back. It:

- symlinks `claude/CLAUDE.md` → `~/.claude/CLAUDE.md`, `rules/` → `~/.claude/rules`, and `vim/.vimrc` → `~/.vimrc`
- copies `claude/settings.json` → `~/.claude/settings.json` only if none exists (it's copied, not linked, because Claude Code rewrites that file; if one exists and differs, the script says so and leaves it)
- installs `ruff` and `ty` via `uv tool` (it stops with an error if `uv` itself is missing)
- registers this repo as the `dot` marketplace and installs the `ds-lifecycle` plugin, if the `claude` CLI is present

`CLAUDE_HOME` overrides the Claude config location (default `~/.claude`), which is also how to dry-run it against a throwaway directory.

## Codex and OpenCode

`install.sh` also sets these up when `~/.codex` / `~/.config/opencode` (or the CLIs) exist:

- **Skills (shared, live):** each `skills/<name>` is symlinked into `~/.agents/skills/`, which both Codex and OpenCode scan. Re-run `install.sh` after adding a skill (the `post-merge`/`post-checkout` hooks do it after a pull or branch switch). Inside this repo, `.agents/skills -> ../skills` does the same at project level.
- **Global instructions:** neither tool supports `@import`, so `scripts/export_harnesses.py` flattens `claude/CLAUDE.md` + its imported `rules/*.md` into `~/.codex/AGENTS.md` and `~/.config/opencode/AGENTS.md` (generated into the gitignored `build/` and symlinked, with a note on where `${CLAUDE_PLUGIN_ROOT}` points). An existing file is backed up first.
- **Agents (generated, symlinked):** the core `agents/*.md` (not plugin agents, see below) become `~/.codex/agents/<name>.toml` and `~/.config/opencode/agents/<name>.md`. Model is left to inherit; OpenCode agents without write tools get `permission.edit: deny`. Re-run `install.sh` after editing an agent (same hooks cover a pull).
- **Not carried over:** `hooks/` (Claude-only) and the Claude plugin itself.
- **Don't also install the plugin in Codex.** Codex's plugin install copies the repo into `~/.codex/plugins/cache/` (a stale snapshot, and a duplicate of the live skills). Use the symlinks instead.
- **Offline (OpenCode):** run `uv sync` once in this repo while online so skill scripts can run with `uv run --project` without network.

## The `app-dev` plugin (web/app work)

A second plugin in the same marketplace, under `plugins/app-dev/`: `/api-design`, `/docker-patterns`, `/app-deploy`, `/database-migrations`, and the `web-reviewer` agent. It targets the web side of the stack (Next.js + Supabase, FastAPI, Docker, k3s), documented in the opt-in `rules/web.md`.

It is not installed globally, so DS repos don't load its skill descriptions. Enable it in a web repo:

```bash
cd ~/path/to/web-repo
claude plugin install app-dev@dot --scope project
```

Codex and OpenCode have no per-project plugin switch, so `install.sh` exports **only the core skills and agents by default**. To include a plugin, name it: `DOT_PLUGINS=app-dev ./install.sh` (space-separated for several). This keeps web-only skills and the `web-reviewer` agent out of a shared or work setup. Skills already linked into `~/.agents/skills` from an earlier run stay until you remove them.

**Work profile.** `DOT_PROFILE=work ./install.sh` appends `rules/work.md` (parallel reviewers, fan-out exploration) to the generated Codex/OpenCode `AGENTS.md`. Add `DOT_WORK_MODEL=<model>` and `DOT_WORK_EFFORT=<effort>` to pin the Codex agents' model and reasoning effort; without them agents inherit the parent's. Read-only agents always get `sandbox_mode = "read-only"` in Codex.

The web and TypeScript rules are opt-in too: in a web repo, add `@~/.claude/rules/web.md` and `@~/.claude/rules/typescript.md` to that repo's `CLAUDE.md`.

## `claude/` and `rules/`

- `claude/CLAUDE.md` is the global Claude Code instruction file (behavioral guidelines). It pulls in `rules/*.md` via `@~/.claude/rules/...` imports.
- `rules/` holds standards, one short file per domain. Always loaded (imported by `claude/CLAUDE.md`): `stack.md` (the core default stack), `python.md`, `sql.md` (Postgres-first), `databricks.md`, `ml.md`, `notebooks.md`, `git.md` (includes the worktree-by-default workflow), `concise.md`. Opt-in per repo (not imported, so never loaded in Python/Databricks work or exported to Codex): `web.md` and `typescript.md`. Long checklists stay in skill `references/`; rules are only the standards you want applied everywhere.
- **Changing the stack:** edit `rules/stack.md` (and the matching language rule), then re-run `./install.sh` so the Codex/OpenCode copies regenerate. Claude Code reads the files live. Defaults only steer new work; existing repos are not touched. Keep the rules under about 16 KB total, since Codex caps combined instruction files at 32 KiB.
- `claude/settings.json` is the portable subset of `~/.claude/settings.json`. Machine-specific entries (iTerm hooks, absolute marketplace paths) are left out, and `enabledPlugins` is the work baseline (`ds-lifecycle`, `databricks`, `security-guidance`); add web tooling per project with `--scope project`.

## Install (Claude Code)

To try the plugin without cloning, run `/plugin marketplace add mbatacan/dot` and then `/plugin install ds-lifecycle@dot`.

`install.sh` does this for you from a clone; the manual steps are:

```bash
claude
/plugin marketplace add ~/git/dot
/plugin install ds-lifecycle
```

This loads the repo live — editing a skill here takes effect immediately, no copy or sync step.

## Install (Codex CLI)

Codex's skill format (`SKILL.md` + `scripts/` + `references/`) matches this repo's layout. A project-scoped symlink is already checked in (`.agents/skills -> ../skills`), so Codex picks up the same skills automatically when run from (or `-C`-pointed at) this repo — nothing to install. For use from other projects, run `./install.sh` (see "Codex and OpenCode" above). We deliberately don't symlink into the *global* `~/.codex/skills/`, since that already holds Codex's own built-in skills.

See `AGENTS.md` for repo-specific notes — it's the Codex analog of `CLAUDE.md`.

## Install (OpenCode)

OpenCode scans `.agents/skills`, which is checked in at the repo root (`-> ../skills`), so skills work when OpenCode runs from this repo with nothing to install. It also reads `AGENTS.md` here. For use from other projects, run `./install.sh`: it links skills into `~/.agents/skills/` and generates `~/.config/opencode/AGENTS.md` and `~/.config/opencode/agents/`. Run `uv sync` once while online if you'll use skill scripts offline.

---

## How skills work

Each skill is a directory with a `SKILL.md` (frontmatter + instructions) and a `references/` folder with longer checklists loaded on demand. Most skills are guidance for the agent. A `scripts/` folder exists only where a computation (statistics, a metrics report) should be exact and testable.

```
skills/<name>/
├── SKILL.md
├── scripts/*.py       # optional — computation only (stats, reports)
└── references/*.md    # optional — long checklists
```

When you type `/eda data/train.parquet target=churn`, Claude reads `skills/eda/SKILL.md`, substitutes `$ARGUMENTS`, and follows the instructions — for `/eda`, running `scripts/eda_report.py` and reporting the result.

See `STRUCTURE.md` for the current skill and agent inventory (regenerate with `/index`). To add a skill, agent, rule, playbook, or a work-only branch, see `docs/extending.md`.

## Adding a new skill

1. Create `skills/<name>/SKILL.md`. Keep it thin — parse args, say what to look at, describe the output.
2. Only if it needs an exact computation (not a judgment), put it in `skills/<name>/scripts/*.py` with type hints and tests in `tests/`.
3. If it needs a long checklist, put it in `skills/<name>/references/*.md` and point to it from SKILL.md.
4. Run `/index` to regenerate `STRUCTURE.md`.

## Tests

```bash
uv run pytest tests/
```

## Pre-commit checks

Every commit runs `scripts/git-hooks/pre-commit`: a gitleaks scan of the staged changes, then `ruff format --check`, `ruff check`, `ty check`, and `pytest`. A failure stops the commit. Nothing is fetched from a hook repo; it only needs these tools on the machine:

| Tool | Install |
|---|---|
| `uv` | `brew install uv`, or your package mirror |
| `gitleaks` | macOS: `brew install gitleaks`. Linux: `sudo apt install gitleaks` where the distro packages it, or a release binary on `PATH` |
| `ruff`, `ty`, `pytest` | `uv sync` (they are in the `dev` group of `pyproject.toml`) |

`./install.sh` links the hook into `.git/hooks` and says which tool is missing. Fix formatting with `uv run ruff format .`. To skip the checks for one commit: `git commit --no-verify`.

---

## Other dotfiles

Unrelated to the Claude Code plugin above — just configs for other tools, kept here for the same reason (versioned, syncable across machines).

- **`vim/.vimrc`** — copy or symlink into place on a new machine: `ln -sf "$(pwd)/vim/.vimrc" ~/.vimrc`. Uses [vim-plug](https://github.com/junegunn/vim-plug); run `:PlugInstall` after linking.
