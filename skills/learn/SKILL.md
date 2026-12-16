---
name: learn
description: >-
  Learn an unfamiliar system (a codebase, a pipeline, a machine or other physical system) over
  several sessions: keep a workspace with the goal, sources, glossary, and what you have learned,
  teach short cited lessons, and quiz the user against the code or the manual. Adapted from Matt
  Pocock's teach skill (MIT). Usage: /learn <system or topic> | /learn quiz [area] | /learn status
disable-model-invocation: true
---

Teach the user a system they have not worked on, across sessions. The first token picks the mode: `quiz` or `status`; anything else is the system or topic to learn.

No argument: continue the one workspace under `learn/`. With several, ask which; with none, ask what to learn.

Examples:
- `/learn`
- `/learn the scoring pipeline`
- `/learn quiz`
- `/learn status`

The workspace lives in `learn/<system>/` in the current repo, or in the current directory outside a repo. Its files and formats are in `references/workspace.md` (in this skill's folder). Read it before writing any workspace file.

## Ground rules

- **Sources over memory.** Every claim cites a source: `file:line` for code, document and page or section for a manual, a URL for public docs, opened in this session. If no source backs a claim, say so and add it to `OPEN.md` instead of teaching it. Never fill gaps from model knowledge for a physical or safety-relevant system.
- **The goal comes first.** If `GOAL.md` is empty, first ask why the user is learning this and what they need to be able to do. Every lesson ties back to it.
- **Glossary terms only.** Once `GLOSSARY.md` defines a term or acronym, use it exactly that way in every lesson.
- **Small steps.** One lesson teaches one thing the user can do or explain afterwards, and fits on one screen.
- **Do not change the system.** Reading code, docs, and data is fine; editing them is not part of learning.

## Modes

**`/learn <system>`**: read the workspace (create it if missing). Pick the next lesson from the goal, `PROGRESS.md`, and `OPEN.md`, aiming just past what the user already knows. Gather sources first: for code, run the `/how` steps on the relevant subsystem; for a manual or PDF, read the relevant sections. If the repo has a `docs/map_out.md`, start from its diagrams and reading order, and check each part you teach from against the code first; where the map is wrong, say so and suggest `/map-out update`. Write the lesson to `lessons/NNNN-<name>.md`, add new terms to the glossary, and end with three quiz questions.

**`/learn quiz [area]`**: question the user on what they have covered, mixing earlier topics in with the recent one. Ask one question at a time and wait. Grade each answer against the cited source, quote the source when the answer is wrong or partly right, and log the result in `PROGRESS.md`. Weak areas come back in later quizzes.

**`/learn status`**: in a few lines, say what the user can now explain, what is shaky (from quiz results), what is open, and the suggested next lesson.

## When to hand off

- A question only a person can answer (why the system is built this way, what happens in operation): add it to `OPEN.md`, and when several pile up, suggest `/tap-in` to turn them into a questionnaire for the system owner.
- A physical system whose layout or flow is hard to follow in words: suggest a figure. Draw it as an inline SVG schematic from the cited source, labelling every part with its glossary term.
- Code history ("why is it like this"): use `/why`.
- A whole repo with no map yet: suggest `/map-out` first, so lessons can follow its reading order.

End each session by updating `PROGRESS.md` and naming the next lesson.
