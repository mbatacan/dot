---
name: huddle
description: >-
  Orchestrate workers from the main checkout: break each goal or feature into steps, hand each step to a
  worker session or agent in its own worktree, check what comes back, send follow-ups, and draft the
  PR. Takes several tasks and more can be added while it runs. One per repo. User-triggered. Usage: /huddle <tasks> | /huddle add <task> | /huddle status [all]
disable-model-invocation: true
---

Huddle: $ARGUMENTS

No argument: use the goals in the conversation. If there are none, ask for them.

Examples:
- `/huddle`
- `/huddle add a Kiro export, and run tests on pull requests`
- `/huddle fix the flaky drift test; add a Kiro export`
- `/huddle add run tests on pull requests`
- `/huddle status`
- `/huddle status all`

`status` reads the queue and plan files and reports each task and its steps: done, running, blocked, or waiting on the user. It also prints the Workers table below, with each row checked against `ps -p <pid>` (or `claude agents`), so a row marked running whose process is gone shows as `lost`. Change nothing.

`status all` does the same for every repo: read each `~/.huddle/*/queue.md` and show one table, open tasks first, then finished ones with the newest first: repo, task, state, finished, PR, ticket, note. Show a column an older file lacks as `-`, never a guess. Below it, name each repo whose owner is gone while tasks are open. Change nothing, and do not become the owner.

## Is this a huddle?

A huddle pays off only with two or more pieces of work that do not depend on each other. For one feature, or a chain where each step needs the one before, the planning, handoffs, and reviews cost more than they save. Say so before claiming the repo, and offer to do it in this session with `/dot-mode <task>` and one read-only reviewer at the end. Go on with a huddle only if the user still wants one. Skip this for `add`, `first`, `drop`, and a huddle that already has open tasks.

Then check which model you run on. If it is Opus and not `opusplan`, ask the user to switch this session to Sonnet, and wait: this session stays open the longest, and Opus costs twice as much per token.

## One huddle per repo

`<repo>` is the folder name of the main checkout, also when you are in a worktree. Run this first in every turn that changes the queue, a plan, or a worker, not only the first turn. A restarted app gives you a new process id, and another session may have taken over while you were idle.

```bash
mkdir -p ~/.huddle/<repo> && (set -C; echo "$CLAUDE_PID $CLAUDE_CODE_SESSION_ID $(date '+%Y-%m-%d %H:%M')" > ~/.huddle/<repo>/owner)
```

No file yet: the repo is yours. If the command fails because the file exists, read it and run `ps -o command= -p <its process id>`:

- **Yours** (same session id): carry on. If its process id is not `$CLAUDE_PID`, write the line again.
- **Someone else's and still open** (the process is a `claude` one): stop, even if this repo was yours earlier. Say since when it is open, and offer to queue the task there. On a yes, add one `queued` row to its task table and change nothing else. Say that the other session picks it up the next time it does something, so the user may want to type there. Start no workers.
- **Someone else's and gone:** say so, write your own line over it, and take over as below.

A new owner reads `queue.md` and every open task's `plan.md` first, checks the Workers table against the running processes, and shows what is still open before adding anything. Delete `owner` when no task is queued, running, or blocked.

Start fresh after each finished task, because every request resends the whole conversation. When a task is done and no worker, reviewer, or wait is running, bring `queue.md` and each open `plan.md` up to date, delete `owner` so the next session can claim the repo, and ask the user to run `/huddle` in a new session for what is left. Start no more steps here unless the user says to stay.

## Tasks

You can hold many tasks. Split the arguments on `;` or lines. Keep `~/.huddle/<repo>/queue.md`, one row per task:

| Task | State | Plan | Branch | Finished | PR | Ticket | Note |
|---|---|---|---|---|---|---|---|

State is `queued`, `running`, `blocked`, `done`, or `dropped`. Finished is the date it became done or dropped. PR and Ticket are links, or `-`; take a ticket only from the user or the branch name. Note is one line: what came out, with its number and what it was compared with; what it is blocked on; or what is next. `/project-update` reads this table, so it must make sense without the plan.

Reread the file before each edit: another session may have added a row. After the session is compacted, reread it and each `plan.md` before acting. Write a decision the user makes in chat into `plan.md` at once, because the next session sees only the files.

- Each task is its own goal: its own plan folder, worker settings, branch, and PR.
- `add <task>` queues another while others run: lock it in, plan it, get its OK, and start it when a worker is free. `drop <task>` stops its workers and marks it `dropped`. `first <task>` moves it up the queue.
- Lock the tasks in together, in one round: ask a question that applies to several once.
- The two-worker limit counts every task. Start steps in queue order, and run steps from different tasks side by side only when their files do not overlap.
- A blocked task waits on the user and does not hold the others.
- When a worker ends, update the queue, then start the next waiting step from any task.

You plan, hand out, and check. You do not edit the repo's files.

## Keep the big picture, look down when needed

Your context holds the goals, the plan, and one line per finished step. Details stay on disk and in the sessions that made them. Read in this order, and stop at the first level that answers the question:

1. `queue.md` and `plan.md`: goals, decisions, one line per step.
2. The first 5 lines of a step's report: status, result, what it needs from you.
3. The reviewer's verdict, at most 10 lines.
4. The named section of the report, or the named lines of the diff.
5. A question to the worker itself, by resuming its session.

Go to level 4 or 5 only when a step is `BLOCKED` or `FAILED`, a probe or check did not come out as expected, the reviewer disagrees with the report, a number looks wrong, or the step touched the split, the test set, a metric definition, or security. Never read a worker's transcript.

- Do not open what workers open: playbooks, stage references, source files, this skill's scripts. Put their paths in the brief.
- Send any command with long output to a file in the plan folder and read its last 20 lines.
- A broad question about the repo goes to a `haiku` reader that answers in at most 10 lines.

For a hard plan or a doubtful report, ask the complex-work role (table below) for a second opinion instead of switching this session to Opus. In Codex the same seat is `gpt-6.2-sol` at low effort.

## Workers table

Keep one table in `queue.md`, so anyone can see what was started without running `ps`. Add a row when you launch a worker, helper, or reviewer, and update it when it ends:

| Task | Step | Worker | Model | Process or session id | Started | Time limit | Branch | State |
|---|---|---|---|---|---|---|---|---|

Started has the date and time. The process id is the `perl` wrapper's, or the id `claude --bg` prints. Launch `perl` and Codex workers with the shell tool's own background option, ending the command with `& echo $! > <step>.pid; wait $!`, and set that option's timeout a few minutes above the step's limit. Without the `wait`, the "completed" notice comes at launch and says nothing about the worker. State is `running`, `waiting on job`, `done`, `blocked`, `failed`, `stopped (time)`, or `lost`. Never delete a row: a finished one is the record. Your own subagents get a row too, with `-` for the process id.

## 1. Lock in the results

Before planning, settle what the user wants to get back, following `skills/lock-in/SKILL.md`: rounds of questions, each with your recommended answer. Read the repo and `docs/ml_spec.md` first and ask only what they do not answer:

- what each goal must produce: code, a finding, a model, a report, a PR
- how to judge it: the check or metric, the baseline, and what result changes the decision
- what the results should look like: tables, figures, diagrams, and where they go. For a page or anything else on screen, make the mock yourself, as step 3 of `skills/dot-mode/references/playbooks/feature.md` describes, and wait for the user's pick before a worker builds it. Do the same when they reject a look.
- what is off limits

## 2. Break it down

For each task, name the likely playbook from the file names in `skills/dot-mode/references/playbooks/` and `skills/ds-mode/references/playbooks/` (the worker's own `dot-mode` makes the final pick), then write steps that each end in a check.

- Data, features, or a model: the steps are the stages in `skills/ds-flow/references/stages.md`, and each stage's exit checkpoint is that step's done check. Run stages in order: the split is locked in the data stage before any feature or model work, and the test set is the user's call. Parallel workers only inside one stage, on the frozen split (`claude/work.md`).
- Anything else: split each feature into phases per `skills/dot-mode/references/playbooks/multi-phase-plan.md`, each ending in a check you can run. Features run in parallel only when their files do not overlap.

A worker cannot reach hosts you did not allow, and its worktree is not the installed checkout. When a done check needs either, plan it as yours: before merge, or right after it. Do not put it in the worker's `DONE WHEN`.

## 3. Get one OK

Show each step's goal contract (`references/report.md`), and a table: step, playbook, worker (which tool and model), files, done check, worker limit, job limit if it has a long job (or `after the estimate`), what it waits for. List the network hosts workers will be allowed to reach, and say that workers commit on their own branches. Wait for the user's OK, then save it as `~/.huddle/<repo>/<goal>/plan.md`: outside every repo, so all workers can reach it and git never sees it.

## 4. Hand out

Write each brief from `references/report.md`: the goal contract, the absolute path of `references/report.md` for the rules and report format (do not copy them in), and an absolute report path beside `plan.md`. Every Claude worker's brief starts with `/ds-lifecycle:dot-mode `, so it runs dot-mode and picks its playbooks. Codex cannot run that command: give it the full path of `skills/dot-mode/SKILL.md` and of each playbook. Put the repo's test, lint, format, and type commands in each done check. At most two workers at once, one worktree and branch each. Each worker may use two helpers. Every worktree is inside the repo: `<repo>/.worktrees/<name>` for the ones you make (`rules/git.md`), and `--worktree` already uses `<repo>/.claude/worktrees/`. A step that builds on another starts from that step's branch: make its worktree yourself (`git worktree add -b <branch> <repo>/.worktrees/<name> <that branch>`) and launch with `claude -p`, since `--worktree` starts from the main checkout's `HEAD`. Ignored files are not copied into worktrees and relative paths break there: when the config names data or a local MLflow store, write a copy with absolute paths in the state folder and name it in the brief. For data work, the data stage writes the test rows to their own file, and every later worker is denied it with `--deny-read`. That covers Claude workers only, not Codex, your subagents, or you.

First write the worker settings, once per goal, from the main checkout. `--deny-read` needs the file to exist, so a data stage gets settings without it: write them again, with it, once the stage has written the test file.

```bash
uv run --project "${CLAUDE_PLUGIN_ROOT}" python "${CLAUDE_PLUGIN_ROOT}/skills/huddle/scripts/worker_settings.py" \
  --repo . --state-dir ~/.huddle/<repo>/<goal> --allow-domain <host> --deny-read <test data>
```

It loads only the `ds-lifecycle` plugin in workers, which makes each start and resume cheaper. Add `--plugin <name@marketplace>` for a step that needs another one, such as `databricks@claude-plugins-official`. It turns on a sandbox that must start, and a guard that blocks pushes, deploys, secret files, skipped commit hooks, new sessions, and a third helper. Never start a Claude worker without it, and never loosen it to get a step through.

Models: a worker or helper that writes code runs on `sonnet`, one that only reads runs on `haiku`. Pass `--model sonnet` or `--model haiku` on every Claude launch.

| Role | Claude | Codex: `-m` | Codex effort |
|---|---|---|---|
| Complex work: planning, review, second opinion | `opus` | `gpt-6.2-sol` | `medium` |
| Builder: writes code | `sonnet` | `gpt-6.2-sol` | `low` |
| Reader: reads and searches | `haiku` | `gpt-6-luna` | `medium` |
| Staff-level: hard modeling, or a step `gpt-6.2-sol` got stuck on | `opus` | `gpt-6.3-astra` | `medium` |

`gpt-6.3-astra` burns usage fast. Use it only for a step the plan marks staff-level, and say so in the plan for the OK. Everything else, review included, runs on `gpt-6.2-sol`.

Name both on every `codex exec`, or it takes whatever the user's config says. If Codex refuses a model or hits its usage limit, say so; do not switch models on your own.

No dollar caps: on a subscription the limit is the usage window, not money. Each step has a worker time limit in minutes (default 45), shown in the plan for approval. Training and other long jobs have their own job limit and run apart from the worker: follow `references/jobs.md` for any step that may run a command over 10 minutes, and whenever you stop a step. A `claude -p` worker runs under `perl -e 'alarm shift; exec @ARGV' <seconds> claude -p ...`, which ends it at the limit; a `--bg` worker's wait command below does the same. A step stopped by time is a `BLOCKED` step: read what it committed, then give it one more round with a clearer goal (section 5) or ask the user.

| Worker | How |
|---|---|
| Claude session | `claude --worktree <name> --model <model> --settings <worker-settings.json> --bg "<brief>"`: it works on branch `worktree-<name>`, commits, and writes the report itself. Start its wait command (below) right after. The repo must have been trusted once. |
| Claude, repo not trusted yet | Make the worktree yourself in `<repo>/.worktrees/<name>`, then in it `perl -e 'alarm shift; exec @ARGV' <seconds> claude -p --model <model> --permission-mode <the user's mode> --settings <worker-settings.json> --output-format json "<brief>"`, run in the background. The output is a list; take `session_id` from its `result` entry, in case the step must be resumed (section 5) with `--resume <session id>` and the same `--settings`. |
| Codex builder | Make the worktree yourself (`git worktree add -b <branch> <repo>/.worktrees/<name>`), then `codex exec -C <path> -m <builder model> -c model_reasoning_effort=<builder effort> -s workspace-write -o <report> "<brief>"`. Its sandbox cannot commit: read the diff first, because committing runs the repo's hooks and Codex's code outside any sandbox. The guard does not apply to Codex. |
| Claude reviewer | A read-only reviewer subagent (`ml-reviewer`, `sql-reviewer`, or `pr-reviewer`), when the user has not approved sending code to Codex. |
| Codex reviewer | `codex exec -C <worktree> -m <complex-work model> -c model_reasoning_effort=medium -s read-only -o <report> "<brief>"` |
| A few tool calls | A subagent, per `skills/dot-mode/references/playbooks/delegation.md`. |

If this session is itself in an isolated worktree, Claude Code refuses any command that runs git in another folder, including `git -C <path>` and a `cd` before it. Run `git worktree add` from where you are, read a worker's branch by name (`git diff origin/main...<branch>`), keep non-git work in the other worktree in its own command, and leave commits there to the worker.

`claude --bg` returns at once and sends no notice when the worker ends. Right after each launch, run this with the shell tool's background option, one per worker: its "completed" notice is the worker ending. Keep the option's timeout above the limit.

```bash
id=<id> limit=<seconds>; SECONDS=0
while :; do
  state=$(claude agents --json --all | python3 -c 'import json,sys; print(next(r["state"] for r in json.load(sys.stdin) if r.get("id") == sys.argv[1]))' "$id") || exit 1
  [ "$state" = working ] || break
  if [ "$SECONDS" -ge "$limit" ]; then claude stop "$id" || exit 1; state="stopped (time)"; break; fi
  sleep 30
done
echo "worker $id: $state"
```

- `done`: check the report (section 5). No report file means it did not finish: read `claude logs <id>`.
- `blocked`: it waits for an answer or an approval. Tell the user to run `claude attach <id>`, then start the wait again with the time left.
- Anything else: record it in the Workers table as `stopped (time)` or `failed`.

A wait ends with your session. After a restart or a takeover, start one again for each `--bg` row still `running`.

If a check cannot run inside the sandbox, run it yourself after reading the diff. Do not widen the sandbox to fit it. On macOS, Chromium cannot start in the sandbox, so browser tests and screenshots are yours. Plan visual work in rounds: the worker commits a page, you render it and send the pictures back.

A session started from the app cannot take `--settings`: use it only when the user is watching. A background worker runs under the user's default permission mode. If that is plan mode, expect it to wait for approval before editing: say so, and let the user choose the mode. If a worker cannot start or stalls, say which and why. Do not quietly do its step yourself.

## 5. Check and escalate

A status is a claim. Reject a report whose sandbox probe did not fail or whose guard probe was not refused.

- `DONE`, in this order:
  1. Read the report's first 5 lines, its two probe lines, and `git diff --stat`.
  2. Give a read-only reviewer that did not write the change the report path, the goal contract, and the branch. It reads all of both and answers in at most 10 lines: `ACCEPT` or `REJECT`; does the diff do what the report says; was a check weakened (a deleted or skipped test, a changed threshold or split); were files outside `SCOPE` touched; is the code safe to run outside the sandbox; and the lines to look at, as `file:line`.
     One full review per step. After a fix round, give a new reviewer only the lines it sent back and the diff since the last reviewed commit, with the same questions; note that commit in `plan.md`. Repeat the full review only for new behaviour, a redesign, or a diff larger than the first. When your own look at the diff shows only wording in docs or comments changed, skip the review.
  3. Only when it says the code is safe to run, run the `DONE WHEN` check yourself, with output to a file and any tracking pointed at a throwaway store.
- `WAITING`: a long job is running; wait for it as in `references/jobs.md`.
- `BLOCKED` for a job limit: give the user the estimate and ask for the limit, then resume the worker with it. It is not a failed try.
- `BLOCKED` or `FAILED`: try one of these, at most twice per step, each in a new round (below):
  - make the goal or the missing fact clearer
  - get one second opinion, from a fresh `opus` subagent or the Codex reviewer. Give it the goal, the blocker, what was tried, and the lines to read, never the whole conversation, and ask for at most 10 lines
  - move a `haiku` reader to `sonnet`
- A new round (a fix, a retry, a follow-up, or review comments) goes to a fresh worker, because a resumed one resends its whole history on every request. Start it with `claude -p` in the same worktree and branch, with the original brief, every decision since, the last report's path, and what to fix. Resume the old session only when the step needs something that lives in it: uncommitted work, a job it started, or one short question about its report.
- Still stuck: stop that step, keep the others running, and ask the user with the goal, what was tried, the blocker, and the option you recommend.

Ask the user at once, without an attempt, when the step would delete data, change the goal or its `DONE WHEN`, touch files outside its scope, read the test set, or concerns security.

A data stage is done when each box in its `spec-template.md` checkpoint is checked or marked `N/A` with a reason. List any box still open in the final table and the PR, and ask before a later step builds on it.

A `claude -p` run cut off by the usage limit or a dropped connection can still say `success`, and a resumed step still has its old report: read `is_error` in its JSON and check that the report is newer than the launch before calling it done. Continue a stopped step in a new round, or with `--resume <session id>` if it left uncommitted work.

If the report has lessons, or you had to correct a worker, or the user corrected you, add a line for each to `~/.dream/inbox.md` in the format under "Note lessons" in `skills/dot-mode/SKILL.md`. Workers cannot write there. `/dream` turns them into proposals; change no skill or rule yourself.

After each step write one line in `plan.md` (what it produced, the number that matters, what is still open), then start the steps that were waiting.

When a step ends, done or stuck, show the user its report without being asked: a line with the result and your verdict (`ACCEPT`, `REJECT`, or not checked), and the report file with any tables, figures, or diagrams the lock-in asked for. Send the files with your file-sending tool if you have one; otherwise give their full paths. Showing a file does not mean you read it in full.

## 6. Hand to the user

One branch and PR per feature, unless the user asks for one. A branch that grew from earlier steps already holds them; merge parallel ones into a new worktree and rerun the checks. Have a fresh worker in that worktree draft the PR: give it the step reports, the reviewer's verdict, and your own check results, and ask it to follow `/pr-description`, add the review aids in `references/report.md` under Results, and write the draft to the plan folder. Read the draft once against `plan.md` before showing it. Push, open, and merge only on the user's yes. Their review comments go to a new round (section 5).

When the user asks for a status or weekly update for other people, or the last open task of a project finishes, use or suggest `/project-update`.

## Definition of done

1. Every task in `queue.md` is done, blocked, or dropped, and every step in each `plan.md` is done, blocked with a reason, or dropped with a reason.
2. Every done step has a report with a command and its output.
3. One claimed check per report was rerun here.
4. The draft PR lists what to look at first and what was not verified.
5. Every Claude worker ran with the worker settings, and its probe failed.
6. Nothing was pushed or merged without a yes.
7. Every finished task has its date, PR, and note in `queue.md`, and `owner` is gone if nothing is open.
