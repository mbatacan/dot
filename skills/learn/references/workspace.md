# Learning workspace

One folder per system: `learn/<system>/`. Plain Markdown so it reads in any editor and diffs in git. Do not commit it if the sources are proprietary or export-controlled; ask the user, and add `learn/` to `.gitignore` if so.

| File | Holds |
|---|---|
| `GOAL.md` | Why the user is learning this and what they must be able to do. Changes only with the user's agreement; note the change in `PROGRESS.md`. |
| `SOURCES.md` | Primary sources, best first: code paths, manuals (title, revision, sections), specs, people who own the system. |
| `GLOSSARY.md` | Terms and acronyms, one line each, as this system uses them. |
| `PROGRESS.md` | What the user has learned and quiz results, newest first. |
| `OPEN.md` | Questions no source answers yet, with who might know. |
| `lessons/NNNN-<name>.md` | One lesson each, numbered in order. |

## GOAL.md

```markdown
# Goal
Why: <the job, project, or decision this is for>
Must be able to: <2 to 4 things, e.g. "trace a fuel-transfer fault from the warning to the valve">
Out of scope: <what we will not cover>
```

## SOURCES.md

```markdown
| Source | Kind | Covers | Trust |
|---|---|---|---|
| <path, doc title and revision, or URL> | code / manual / spec / person | <sections or topics> | primary / secondary |
```

## GLOSSARY.md

```markdown
| Term | Means | Source |
|---|---|---|
| <term or acronym> | <one line, in plain words> | <citation> |
```

## PROGRESS.md

```markdown
## <date>: <lesson or quiz>
Learned: <what the user can now explain or do>
Quiz: <n right of m; which ones were missed and why>
Shaky: <topics to bring back>
Next: <suggested next lesson>
```

## Lesson

```markdown
# NNNN: <one thing to learn>

Goal link: <which "must be able to" this serves>

<The explanation: short, in glossary terms, every claim cited. For code, follow one path end to end.
For a physical system, follow one flow (fuel, power, signal) from source to user, naming each part
and what it does to the flow.>

Read next: <the single best primary source for this, with section>

## Check yourself
1. <recall question>
2. <apply question: "what happens if ...">
3. <question mixing in an earlier lesson>

Ask follow-up questions any time; answers go in the next lesson or OPEN.md.
```
