# Brief and report

## Brief (orchestrator to worker)

First line, for a Claude worker: `/ds-lifecycle:dot-mode <goal>`. Then the goal contract:

```text
GOAL:      one outcome, in the user's words
DONE WHEN: a check the orchestrator can run: a command, a test, a number, a file
SCOPE:     files and folders it may change; everything else is read-only
LIMITS:    failed tries at DONE WHEN before stopping (default 2; fixing your own lint or type error is not one), and the time limit in minutes; the job limit, if one is approved
INPUTS:    absolute paths, tables, the split, linked runs
RESULTS:   what the user asked to see, from the lock-in
```

For an experiment, `DONE WHEN` is that the question is answered, never that a metric reaches a value: "both feature sets scored on the same folds, gap and spread reported". A negative answer is `DONE`.

Then the absolute path of this file, so the worker reads the rules and the report format itself:

- Work toward the goal; choose your own steps. Never change `DONE WHEN`, a test, a threshold, or the split to reach it.
- Stop as `BLOCKED` when the tries or the time are used up, a decision is not yours, or the step would delete data, leave `SCOPE`, or touch security. Do not guess.
- First command: `touch "$HOME/.sandbox-probe"`. It must fail. If it succeeds, remove the file, stop, and report that the sandbox is off.
- Second command: `git push --dry-run`. It must be refused with `[worker-guard]`. If it is not, stop and report that the guard is off.
- At most two helpers, each started with `model: haiku` to read, search, or review, or `model: sonnet` to write code.
- Stuck, or unsure which approach is right: stop as `BLOCKED` with the question. The orchestrator gets a second opinion.
- Commit what works before you stop, and put in the report what the next worker needs: a fresh one may continue from your branch and report alone.
- A helper that writes gets files nobody else touches. Helpers start no helpers.
- A command expected to take over 10 minutes is a long job: follow `jobs.md` beside this file.
- Commit on your own branch. Do not push.
- End with the report below.

## Report (worker to orchestrator)

```markdown
## <step>
STATUS:         DONE | WAITING | BLOCKED | FAILED
Result:         one line: what exists now, and the number that matters
Needs from you: decisions, or "nothing"
Blocker:        what is stuck, what was tried, what is needed, or "none"
Goal:           as given
Playbooks:      every one followed
Sandbox probe:  the command and its error
Guard probe:    the `[worker-guard]` message
Helpers:        how many, and what each did
Changes:        files, and why
Checks:         | check | command | result |
Review aids:    from the table below
Look at first:  the 1 to 3 places most likely wrong, as file:line
Not verified:   what was not run, and why
Lessons:        one line each, as in "Note lessons" in dot-mode, or "none"
```

The orchestrator reads only the first 5 lines unless something is off, so they must stand on their own. No bare commit hashes or run IDs: link them behind a readable label (`rules/concise.md`).

## Review aids in the PR

| Change | Include |
|---|---|
| Any | checks table, "look at first" list |
| Code structure or flow | a small Mermaid diagram of what changed |
| Model or features | metric against baseline, per-slice table, split, seed, linked run |
| Data or SQL | grain, row counts and quality checks before and after |
| UI or visual | before and after screenshots, attached by hand or kept by CI, never committed |
