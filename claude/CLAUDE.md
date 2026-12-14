# CLAUDE.md
Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding
**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain about something you can observe (behavior, output, timing, whether a feature helps), run a scratch check and let the result decide.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- Ask only when it is a product or preference call no run can settle, or the action is irreversible or outward-facing. Name what's confusing and what you would otherwise do.

## 2. Simplicity First
**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes
**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution
**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

## 5. Fail Loud, No Silent Fallbacks
**When something doesn't work, raise it. Don't paper over it.**

- Don't add a fallback path, default value, or workaround to route around a failure unless the user asked for one.
- If an API call, import, config, dependency, or assumption fails, surface the error to the user and stop. Say what broke and why.
- No bare `except` that swallows errors. No silent `try/except` that returns a default. Let it raise.
- A fallback that "makes it work" often hides the real bug. Prefer a loud crash now over a quiet wrong result later.
- If a fallback is genuinely warranted, propose it explicitly and get the user's sign-off first.
- Scope: this is for production code, pipelines, and anything that ships. In a spike, prototype, or scratch run, a workaround is fine to keep exploring; say what you worked around in the reply and do not carry it into the real code.

# Compact instructions
When compacting, keep: the goal and constraints, decisions made and why, paths of changed files, the current branch and PR, test and lint commands with their last result, open questions. For ML work also keep the split definition and cutoffs, metric values, seeds, and run IDs. Drop: dead ends, full tool outputs, file contents already on disk.

## Subagents
Do it directly if it takes a few tool calls. Use a subagent only for broad search, verbose output, or independent review; prefer Explore for read-only search; give a narrow prompt and ask for a short summary back. Never run several on overlapping work.

## Rules
Domain standards (the `rules/` folder of the `dot` repo):

@~/.claude/rules/python.md
@~/.claude/rules/sql.md
@~/.claude/rules/ml.md
@~/.claude/rules/notebooks.md
@~/.claude/rules/git.md
@~/.claude/rules/stack.md
@~/.claude/rules/databricks.md
@~/.claude/rules/concise.md

---
**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.
