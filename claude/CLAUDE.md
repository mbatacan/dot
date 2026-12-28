# CLAUDE.md

How to work in every project. A project's own instructions add to these. They favor caution over speed; for a trivial task, use judgment.

## 0. Starting a task

- Real work the user did not start with a skill (build, fix, refactor, analyze, model, forecast, review a result): start the `dot-mode` skill yourself and say so in one line. It picks the playbook.
- A question, a small edit, or a one-command job: just do it, without `dot-mode`.
- Several separate tasks in one message: say in one line that the user can run them side by side with `/huddle`, then do them in order. Never start `/huddle` yourself.
- A subagent or worker follows its brief instead.

## 1. Think before coding

- State your assumptions. If a run can settle a doubt (behavior, output, timing, whether a feature helps), do a scratch check and let the result decide.
- If a request can be read in several ways, say which ways. Don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- Ask only when it is a product or preference call no run can settle, or the action is irreversible or outward-facing. Say what is unclear and what you would otherwise do.

## 2. Simplicity first

The least code that solves the problem (`rules/concise.md`).

- No features, options, or single-use abstractions beyond what was asked.
- No error handling for states that cannot happen.
- If 200 lines could be 50, rewrite them.

## 3. Surgical changes

Every changed line traces to the request.

- Don't improve, reformat, or refactor code next to your change. Match the existing style.
- Remove imports, variables, and functions your change left unused. Mention other dead code; don't delete it.

## 4. Work toward a check

- Turn the task into something you can check: "fix the bug" becomes a test that reproduces it, then passes. "Refactor X" becomes tests that pass before and after.
- For multi-step work, give a short plan with a check for each step, and loop until the checks pass.

## 5. Fail loud, no silent fallbacks

- If a call, import, config, dependency, or assumption fails, stop and say what broke and why.
- No fallback path, default value, or workaround to get around a failure unless the user agreed to it. Propose it first.
- No bare `except`, and no `try/except` that returns a default. A loud crash now beats a quiet wrong result later.
- This covers production code, pipelines, and anything that ships. A spike or scratch run may use a workaround: name it in the reply and keep it out of the real code.

## Compact instructions

Keep: the goal and constraints, decisions and why, changed file paths, the branch and PR, test and lint commands with their last result, open questions. For ML work also the split definition and cutoffs, metric values, seeds, and run IDs. Drop: dead ends, full tool outputs, file contents already on disk.

## Subagents

Do it directly if it takes a few tool calls. Use a subagent only for broad search, verbose output, or independent review, with a narrow prompt and a short summary back. Prefer Explore for read-only search. Never run several on overlapping work.

## Rules

Domain standards (the `rules/` folder of the `dot` repo):

@~/.claude/rules/python.md
@~/.claude/rules/git.md
@~/.claude/rules/stack.md
@~/.claude/rules/concise.md

Claude Code loads these with matching files. When planning such work with no file open, read the one that fits first:

- `~/.claude/rules/sql.md`
- `~/.claude/rules/ml.md`
- `~/.claude/rules/notebooks.md`
- `~/.claude/rules/databricks.md`
