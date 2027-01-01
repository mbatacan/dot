# Changelog

Format: [Keep a Changelog](https://keepachangelog.com). Newest first. Written for someone who uses the skills, not for someone reading the diff.

## Unreleased

### Added
- `/ds-mode` is the data science entry point: say what you have and what you want, and its index names the playbook and the guide to open. `/dot-mode` hands data, model, metric, and sensor work to it. The ten data science playbooks moved there; areas with no guide yet (alerting, prognostics, signals, control, and others) are listed as gaps.
- `/dream upstream` checks what is new outside: the mattpocock/skills and cursor/plugins (pstack) repos, releases of the main data science libraries, and at most 5 method-news items from primary sources. It writes a one-page digest and at most 5 proposed edits to `~/.dream/upstream-<date>/`, remembers what it has seen in `~/.dream/upstream.md`, and changes nothing until you accept in `/dream review upstream`. Text it fetches is only data: it never makes the agent run a command, install anything, or follow a link. Watch the first run before scheduling it. It sets up no schedule; you choose when to run it.

### Changed
- Skill descriptions are less likely to be cut: the longest are shorter, and the settings template gives the skill list 2% of the context window instead of 1%. An existing `~/.claude/settings.json` needs `"skillListingBudgetFraction": 0.02` added by hand.
- The SQL, ML, notebook, and Databricks rules load only with matching files in Claude Code. Codex and OpenCode still get all of them.
- Claude can start `/lock-in` itself when a plan has open decisions. `dot-mode` now suggests `/tap-in`, `/release`, and `/capture`, which only you can start, instead of trying to run them.
- Guidance caught up with new library releases: the L1 feature selection example no longer uses the removed `penalty` argument, and there are notes on recalibrating after scikit-learn 1.10 and retuning after XGBoost 3.5.
- Data science and ML pull requests lead with results: Results starts with a table of artifacts (metric tables, plots, files, runs, notebooks), each one opened before it is cited and marked `matches`, `differs`, or `not checked`. Comparisons give an effect size, a confidence interval, and a test, or say why not. The PR reviewer and ML reviewer open the artifacts and compare their numbers with the claims. Other PRs are unchanged.
- `/clean agents` finds instructions written for older models in `CLAUDE.md`, rules, and skills: cut what the repo already shows, turn what a check could catch into a check, and keep judgment lines only if they change behaviour, after one run with and without.
- A speedup now has to name what limits it, count errors, confirm the work happened, and be run 5 times on each side, alternating; a gap inside the spread is no difference.
- A test's mock may return or raise only what the real dependency would.
- `/review` and the PR reviewer start with a Request section: what the request asked for that is missing, and what was added that nobody asked for.
- `/dream` also looks for missing information and tool calls that cost far more context than they were worth.
- For a change you will see on screen, the feature playbook now has the agent show a mock before building, then open the running page for you, say whether it shows demo or real data, and put images you have to choose between on one numbered page.
- `/huddle` plans a done check a worker cannot run (a blocked host, the installed checkout) as the orchestrator's own.
- For anything that moves, the feature playbook now has the agent record it, look for jumps frame by frame, and give you the video to judge.
- A mock shown before building uses the app's real art, fonts and colours, and anything new in it is made to the same standard. App screens to review come as a page you can click through.
- `/dream` now reads messages you send while the agent is working (it used to drop them), and counts subfolders and `.worktrees/` folders under their repo.
- `/huddle` no longer trusts an old report after a worker is cut off, and plans browser checks on macOS as its own.
- After a merge, the git rule has the agent remove the worktree and branch and stop what it started. Pull requests are named by what they hold, not by number alone.
- `/dream upstream` searches arXiv over `https`.
- The settings template now defaults to Opus at low effort, instead of `opusplan` at medium. An existing `~/.claude/settings.json` is not changed.
- `/huddle` says how to work when its own session is locked to a worktree, where git commands in another folder are refused.
- `/huddle` shows you a mock of anything on screen and waits for your pick before a worker builds it, and again when you reject a look.
- `/huddle` uses less. For one feature, or steps that each need the last, it suggests a single `/dot-mode` session with one reviewer. It asks you to switch to Sonnet when it is on Opus, and to carry on in a new session after each finished task.
- `/huddle` workers no longer use the advisor, which Claude Code turns off on January 5, 2027. A stuck step gets one short second opinion instead. The settings template no longer sets an advisor.
- `/huddle` gives each fix round to a fresh worker instead of resuming the old one, and reviews a step in full once, then only what changed.
- `/huddle` workers load only the dot plugin. Pass `--plugin` to `worker_settings.py` for a step that needs another, such as Databricks.
- A huddle worker's `git push` or other blocked command after a `#` comment line is now refused, and an apostrophe inside a heredoc no longer blocks an ordinary edit. The guard no longer reads heredoc text, so a command fed to a shell that way is not caught.
- The worktree check no longer blocks `git -C <other repo> worktree add` when the worktree is placed correctly in that repo.
- Before removing a worktree, the git rule now has the agent look for ignored files, which removal deletes without warning, and save the ones worth keeping.
- Claude can now start `/dream` itself, so a scheduled nightly run works. It still writes proposals only, and applies none without your yes.
- Worktrees now stay inside the project: `.worktrees/` for the ones you or `/huddle` make (any tool, Codex included), and Claude Code's own `.claude/worktrees/`. One set of folder permissions covers both, and a hook blocks `git worktree add` anywhere else.
- `/huddle` gives long jobs such as training their own limit, apart from the worker's 45 minutes, and stopping a step now also stops what it started. Before, a stopped worker could leave training running unwatched.
- `/huddle` now picks the Codex model by role instead of using your Codex default: `gpt-6.2-sol` for review, complex work, and building (low effort for building), `gpt-6-luna` for reading. `gpt-6.3-astra` is kept for staff-level steps such as hard modeling, because it uses up your Codex limit fast, and the plan flags those for your OK. The `/huddle` session itself now runs on Sonnet (or `opusplan`) instead of Opus, with a complex-work worker for hard calls.
- `/huddle` now hears back from background workers: it is told when one finishes, waits on an approval, or reaches its time limit, and stops it at the limit. When a step ends, it shows you the report and the results you asked for.
- `/project-update` writes a weekly update across projects, or one project's update, from huddle task lists, specs, and merged work. It is grouped by project, gives every number its comparison, and posts nothing.
- One `/huddle` per repo: a second session offers to queue your task with the first, or takes over if it has ended. `/huddle status all` shows every repo's tasks in one table, with finish date, PR, ticket, and a note.
- Claude starts `/dot-mode` on its own for multi-step work and says so; questions and small edits skip it. It suggests `/huddle` for several tasks but never starts it.
- The global instructions are shorter. The web, TypeScript, and design rules were loading in every session by mistake; they now load only with matching files. The work profile moved to `claude/work.md`, so it no longer loads on a personal setup.
- `/dot-mode` and `/huddle` note lessons as they work (a correction, a repeated failure, a wrong step in a skill), one line each in `~/.dream/inbox.md`. `/dream` checks the notes and proposes edits; nothing changes without your yes.
- `/forecast` guides work on values over time, including sensor data: dropouts, stuck readings, which filling methods use the future, testing from past dates, ranges, and a list of models with their licences.
- `/experiment` plans a test (what to randomize, sample size, when to stop) or judges a change that was not randomized. `/explain-model` says what a model relies on and why it gave an answer, in plain words.
- `/dot-mode` has `forecast` and `experiment` playbooks. One validation guide is shared by planning, training, evaluation, and forecasting. `/ds-ml-planning` no longer suggests MAPE as the main forecast metric.
- `/reframe` explains an idea simply, teaches the words experts use for it, and rewrites your description with them; `/reframe simple <topic>` gives only the explanation.
- The bug-fix playbook starts from one command that shows the bug, shrinks the case, and ranks several causes before fixing. `/dream` proposes a check, not a rule, for a mistake seen twice.
- Added a third-party notice for the parts adapted from pstack.
- `/eda`, `/data-quality`, `/data-clean`, `/model-test`, `/train`, and `/mlflow-compare` are now guides: what to look for, the traps, and what done means, with the method left to the agent. Their scripts are gone. `/stat-test`, `/drift-check`, and `/model-eval` keep theirs as one tool among others.
- `install.sh` names links to skills that no longer exist, with the command to remove each.
- `/dream` reads recent Claude Code and Codex sessions and proposes edits to skills, rules, memory, and docs, with the source of each; `/dream review` applies the ones you accept. It replaces `/reflect`, now `/dream session`.
- The `/huddle` orchestrator keeps only goals, the plan, and one line per step; it reads the top 5 lines of a report and a 10-line review, and opens details only when something is off.
- `/huddle` keeps a Workers table (process id, start time, time limit, branch, state) in its queue file, and `/huddle status` checks it against the running processes.
- `/huddle` workers have a time limit in minutes (default 45) in place of a dollar cap, which means little on a subscription; the plan shows each limit for approval.
- `/clean` replaces `/deslop`, `/trim`, `/tidy`, and `/notebook-clean`, with modes `prose`, `code`, `docs`, `notebook`, and `repo`. Its `code` mode also finds dead code and bad code (swallowed errors, SQL built from strings, copied logic). The old four commands are gone.
- `/huddle` now takes several tasks, accepts more while it runs (`add`, `drop`, `first`), and keeps them in a queue file; the two-worker limit is shared across tasks.
- Added `docs/dot-mode.md`: how `/dot-mode` routes a task, the playbooks that exist, and how `/huddle` works. The README now leads with `/dot-mode`.
- `/dot-mode` now picks a data science playbook first for data, feature, model, and metric tasks, and names the playbook it used.
- Docs, code, and PR text show readable links in place of commit hashes and run IDs; tables use business keys before hashed ones.
- Removed the `app-dev` plugin; the repo is now one plugin.
- The README covers using the skills; `SETUP.md` has a prompt an agent follows to set them up.
- The shared `claude/settings.json` no longer turns on remote control, push notifications, or a status line.
- Agents now work in a git worktree by default, branched from the current `HEAD` of the repo they were opened in.
- `deploy-check`, `ci-setup`, `pr-reviewer`, and `/test` use uv, ruff, and ty in place of Poetry, black, and mypy.
- Added third-party notices for the skills adapted from mattpocock/skills.
- Removed the `.codex/skills` link; Codex reads `.agents/skills`.
- Every skill works with no argument: each says what it uses instead (the branch diff, `docs/ml_spec.md`, the file under discussion) and when to ask, and lists example invocations. Arguments still override. `/docs` with no mode now runs `drift`; `/map-out` with a map already present runs `update`.
- Project layout and `rules/python.md` name three layers (thin scripts, reusable code, Pydantic schemas) with imports pointing down only. Data contracts and config are Pydantic models; pandera is no longer the default.
- dot-mode: a `new-repo` playbook (map, learn, ask the owner), and the playbooks and trigger table now point to `/lock-in`, `/tap-in`, `/review`, `/ds-tech-review`, `/model-test`, `/model-toolbelt`, `/mlflow-compare`, `/capture`, and `/reflect` where each applies.
- `/docs architecture` is removed; `/map-out` writes the architecture doc.
- `docs/architecture.md` is removed; `docs/map_out.md` replaces it.
- Every commit in this repo now runs gitleaks, `ruff format --check`, `ruff check`, `ty check`, and `pytest` through `scripts/git-hooks/pre-commit`, which `install.sh` links. It uses tools already installed (`uv`, `gitleaks`) and fetches no hook repos, so it works where outside repos are blocked. `.pre-commit-config.yaml` and the `pre-commit` tool are no longer used here.
- `/setup-precommit` writes local hooks only (`uvx` and `uv run` for the Python tools, a `gitleaks` binary for secrets) and installs `pre-commit` with `uv tool install`. It no longer points at GitHub hook repos.
- The `data-engineer` and `ml-engineer` agents no longer match a fixed list of tools. They read the project to find what fills each role (orchestration, engine, validation; framework, tracking, data versioning) and use that tool's own commands.
- `install.sh` adds `post-merge` and `post-checkout` git hooks that re-run it on `main`, so Codex/OpenCode exports and skill links follow a pull or a switch to `main`.
- `pr-reviewer` reads the shared review checklist instead of keeping its own copy (Correctness moved into it).

### Fixed
- `install.sh` refuses to run from a worktree, and the type check no longer needs the optional `mlflow` group.
- `/model-eval` report ends with a Caveats section (inferred task, positive class, skipped calibration, coarse `y_prob`, slices under 30 rows, eval-set Brier baseline); `--task` overrides the guess; multiclass with `y_prob` and string labels no longer crash.
- `/model-eval` report: float-encoded 0.0/1.0 labels are treated as classification, slice tables show every metric with the full data's averaging, and rows with a missing slice value are kept.

### Added
- `/huddle`: break goals into steps, hand each to a worker in its own worktree, check the reports, and draft the PR.
- The repo has its own architecture doc (`docs/map_out.md`, written with `/map-out`) and a docs site: `zensical.toml` at the root and a `docs` workflow that builds it for GitHub Pages (run by hand; Pages is off).
- `/map-out` maps a repo you are new to as one Markdown doc, `docs/map_out.md`: the problem it works on, UML diagrams in Mermaid (component, sequence, class, activity or state) with every label a real path, a reading order, and open questions. A script reads the repo's structure first (imports, classes, entry points, most-imported files) into `docs/map_out.graph.json`, so the diagrams start from facts; `/map-out update` uses it to find what changed.
- `/map-out` maps are viewed as a Zensical site (`uv run --no-project --python 3.12 --with zensical zensical serve`): a dark blue page with one palette for every diagram, right-angle arrows on the component diagram, a ZenUML sequence diagram, and labels that lines never run through. The skill copies `zensical.toml`, a stylesheet, and a script into the mapped repo. GitHub still shows the Markdown, in its own colours and without the sequence diagram.
- `rules/design.md`: the default look for docs sites, diagrams, and internal tools (dark blue palette, IBM Plex Sans and Mono, no line through text, no boxes behind labels). Opt-in per repo, like `rules/web.md`; `/map-out` reads it when drawing.
- `/learn` starts from a repo's map when there is one; the feature and bug-fix playbooks end by suggesting `/learn` on the change.
- `/learn` teaches an unfamiliar system (code, pipeline, or physical system like a machine) over several sessions: a workspace with the goal, sources, glossary, and progress, short cited lessons, and a quiz mode graded against the code or manual.
- `/lock-in` interviews you in rounds, each question with a recommended answer, until a plan has no open decisions.
- `/tap-in` turns questions only an expert can answer into a questionnaire for them.
- `/wtf` re-explains the last message plainly.
- `ds-flow` has a project layout (one package per stage, thin scripts, config values in `configs/`); the DS playbook scaffolds from it and `/tidy` reports missing stage packages.
- `/dot-mode` has an end-to-end DS project playbook plus playbooks for data prep, features, deploy, and drift monitoring, so DS work routes through the lifecycle skills.
- `/drift-check` adds chi-square, Cramér-von Mises, Holm-adjusted p-values, and a `--classifier` multivariate test, plus a guide to choosing a drift detector (including advanced ones).
- Stage skills end with a `Next:` line from `ds-flow`'s stages; `/reflect` reads reverted decision-log rows; README lists where project state lives.
- `encode-lessons-in-structure` suggests `/capture` once when a user-specific job repeats.
- `/capture` turns a job you repeat into a playbook an agent can run: it interviews you, writes the job's `SKILL.md` with a Definition of done, and keeps reusable files in a toolbox.
- Eight key skills (planning, cleaning, features, model dev, eval, deploy, tech review, PR text) now end with a Definition of done: 5 to 10 checks with evidence.
- A `delegation` playbook for handing work to a subagent, a `match-oversight-to-risk` principle, and marked human gates in the ds-flow stages. Based on "Intelligent AI Delegation" (arXiv 2602.11865).
- Every agent report now ends with Evidence and Not verified; the decision log gains a `by` column.
- `/tidy` audits an existing repo against the dot rules and fixes it group by group after approval.
- `/deslop` finds stock phrases, narrating comments, and ML claims with no number, and proposes rewrites.
- `/dot-mode` named principles (13) and eight more playbooks: opening-a-pr, shipping, perf-issue, prototype, eval, multi-phase-plan, session-pickup, pause-safely.
- `docs/extending.md`: how to add skills, agents, rules, playbooks, plugins, and keep a work branch.
- `/docs` modes for docstrings, architecture diagrams, module specs, and drift checks; `/release` for version bumps and changelog entries on GitHub or GitLab.
- `/trim` finds code, comments, and docstrings that can be cut, plus a plain-names and concision rule.
- `/how`, `/why`, `/blast-radius`, `/reflect`, `/ketchup`, and `/dot-mode` task router with playbooks.
- Work profile (`DOT_PROFILE=work`): parallel-subagent guidance and optional model and reasoning-effort settings for Codex agents.
- Reference pages: metric checklist, hillclimb loop, decision log, verify-the-artifact.

### Changed
- `/trim`, `/deslop`, `/docs drift`, `/tidy`, `/notebook-clean`, and `/feature-engineering` are guidance only: the agent reads and judges, with no scan scripts to run. Statistics and report scripts (`/stat-test`, `/eval`, `/drift-check`, and others) stay.
- Read-only Codex agents run in a read-only sandbox.
- Feature audit prints how many model fits it will run and advises pre-filtering wide tables.
- `/stat-test groups` treats 0/1 outcomes as proportions; the feature audit keeps missing-value indicators for linear and forest models.

### Fixed
- GitLab support in `/pr-description`, `/why`, `pr-reviewer`, and `ci-setup`; README, AGENTS, and STRUCTURE no longer describe every skill as script-backed.


## 0.2.0

### Added
- Feature audit with time and group holdout, a "without the suspects" pass, and opt-in ablation.
- `/stat-test` with nonparametric defaults, effect sizes, and paired model comparison.
- Skills map with mermaid diagrams, and a test that keeps it complete.

### Changed
- Install links everything into the repo; backups go to `~/.dot-backups`, and `./install.sh --restore` undoes it.

## 0.1.0

First version: data science lifecycle skills and agents, Codex and OpenCode export, opt-in `app-dev` plugin.
