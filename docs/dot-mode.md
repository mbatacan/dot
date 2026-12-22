# dot-mode and huddle

Every skill can be run by hand, but you rarely need to pick one. Describe the task to `/dot-mode`, and it chooses the playbook, brings in the skills that playbook names, and sets how much to check before it says done. Claude also starts it on its own for multi-step work, and says so; a question or a small edit skips it. For several tasks at once, `/huddle` runs them through workers: Claude suggests it and you start it.

| You have | Run | What happens |
|---|---|---|
| One task | `/dot-mode <task>` | Reads the matching playbooks, does the work in a worktree, replies `Playbooks: <list>`, outcome, evidence, what was not verified |
| Several tasks, or one big one | `/huddle <tasks>` | Settles what you want back, splits each task into steps, hands steps to sandboxed workers, checks their reports, drafts the PRs |
| A skill you know you want | `/<skill>` | Runs that skill alone |

## How dot-mode routes

1. Is it only a question about how something is computed or shaped? Then `investigation.md`.
2. Does it touch data, features, a model, a metric, or an analysis? Then a data science playbook sets the order of work. General playbooks join it, never replace it.
3. Otherwise the general table picks one or more playbooks.
4. A trigger table adds skills at the right moment: `/how` before changing unfamiliar code, `/stat-test models` before calling a winner, `/clean code` before a PR.
5. Named principles (`smallest-change`, `prove-it-works`, and others) shape decisions, and the reply says which ones did.

`/ds-flow` is the stage tracker behind the data science playbooks. `ds-project.md` calls it for you, so you only run it yourself to see where a project stands.

## Playbooks

Playbooks are in `skills/dot-mode/references/playbooks/`. Each is a short numbered list that ends in a check.

**Data science**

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

**Any task**

| Playbook | Use it for |
|---|---|
| `new-repo` | A repo you have not worked in |
| `investigation` | A read-only question about how or why |
| `bug-fix`, `feature`, `refactor`, `perf-issue` | Broken, new, restructured, or slow code |
| `spike`, `prototype` | A throwaway experiment, or a sketch that settles a design fork |
| `multi-phase-plan`, `long-run` | Work in phases, or unattended work |
| `delegation`, `fable-playbook` | Handing work to a subagent, or structuring a task a smaller model will carry out |
| `opening-a-pr`, `shipping` | Getting a change ready, and landing it |
| `session-pickup`, `pause-safely` | Returning to work, and stopping mid-task |

## How huddle works

You talk to one orchestrator session, which runs on Opus. It plans, hands out work, and checks results. It never edits the repo itself.

1. **Lock in.** It asks what each task must produce, how to judge it, what the results should look like, and what is off limits, with a recommended answer for each.
2. **Break down.** Each task gets steps. Data science tasks follow the stages in `skills/ds-flow/references/stages.md`, and every other task gets phases that each end in a check.
3. **One OK.** You see every step's goal, files, done check, worker, model, and time limit in one table. Nothing starts before your yes.
4. **Hand out.** Each step goes to a worker in its own worktree and branch, and the worker starts by running `/dot-mode`, so it picks its own playbooks. At most two workers run at once, each with up to two helpers. Code is written on Sonnet and read-only work runs on Haiku. Every worker can ask the Opus advisor.
5. **Check.** A worker's status is a claim. A reviewer that did not write the change reads the full report and diff and answers in at most 10 lines, then the orchestrator reruns the done check. A stuck step gets a clearer goal, a second opinion, or a stronger model, and then comes to you.
6. **Hand over.** One branch and PR per task. It pushes and opens nothing without your yes.

Workers run in a sandbox with a guard against pushes, deploys, secret files, and skipped hooks: see [sandbox.md](sandbox.md).

### What the orchestrator keeps in mind

It holds the goals, the plan, and one line per finished step. Everything else stays on disk: it reads the top 5 lines of a report and the reviewer's verdict, and opens the full report, the diff, or the worker's session only when a step is stuck, a check fails, the reviewer disagrees, or the step touched the split, the test set, a metric, or security. That keeps room for many tasks in one session.

### Several tasks

Give the orchestrator a list, or add to it as you go. It keeps `~/.huddle/<repo>/queue.md` with every task's state and one plan folder per task.

- `/huddle <task 1>; <task 2>` starts with all of them. `add <task>` queues another while others run. `drop <task>`, `first <task>`, and `status` change or show the queue.
- Lock-in covers all tasks in one round, so a question that applies to several is asked once.
- The two-worker limit is shared across every task. Steps from different tasks run side by side only when their files do not overlap.
- Each task has its own branch, worker settings, and PR, so one failing task does not hold the others.
- The queue file also holds a Workers table: every worker, helper, and reviewer with its process id, start time, time limit, branch, and state. `/huddle status` checks each row against the running processes.
- The orchestrator is told when a worker ends, is waiting on you, or hits its time limit. To watch a background worker yourself: `claude agents`, `claude logs <id>`, or `claude attach <id>`.
- Training and other long jobs have a separate limit. The worker estimates the run time, you approve a job limit, and the job runs on its own while no model is working, so waiting costs no usage. A run past its limit that is still writing is brought to you, not killed.
- When a step ends, you get its result, the reviewer's verdict, the report, and the figures or tables you asked for.
- The queue file is the memory: after a long session is compacted, the orchestrator rereads it.
- One huddle per repo. A second session sees that the first is open and offers to queue your task there; if the first has ended, it takes over from the files.
- `/huddle status all` shows every repo's tasks in one table.
- `/project-update` turns those files, project specs, and merged work into a weekly update or one project's update, as text you paste in yourself.

## Lessons

When a task teaches something (a correction, a repeated failure, a wrong step in a skill), dot-mode and huddle add a line to `~/.dream/inbox.md`. `/dream` checks those lines and proposes changes for you to accept. `/dream upstream` does the same for outside sources (two skill repos, library releases, method news): a one-page digest and at most 5 proposals, reviewed with `/dream review upstream`. Outside text is data: it never makes the agent run a command, install anything, or open a link it asks for. Watch the first real run before you schedule it.

## What does not go through dot-mode

Skills that only you can start (`/huddle`, `/lock-in`, `/release`, `/capture`) are never run for you; dot-mode suggests them when their trigger fires.
