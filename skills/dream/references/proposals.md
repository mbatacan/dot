# Proposals: where they go and how they look

## Where a lesson goes

Pick the first row that fits. Prefer one changed line in a file that exists over a new file.

| The lesson is | Goes to |
|---|---|
| Something a check could catch | A test, lint rule, or hook, named in the "Rules and what enforces them" table in `CLAUDE.md`. The proposal names a real past mistake the check must fail on; show that failure when applying it |
| True in any project | A skill, its `references/`, or `rules/*.md` in dot, in general words |
| How this user likes to work | The global `CLAUDE.md` or a `feedback` memory note |
| True only in one project | That project's `CLAUDE.md`, or its memory when it is private or still changing |
| An idea tried and reverted | The project's decision log: "do not retry X: why" |

dot may be public. A proposal for it carries the general lesson only: no project names, people, paths, or quotes from a transcript. Lessons from work sessions stay on the work machine.

## Format

```markdown
# Proposals, <date>

Sessions read: <projects, and the dates covered>

## 1. <what changes, in one line>
Status:   open
Change:   add | edit | merge | remove
File:     <absolute path>
Edit:     the exact old and new text
Why:      what went wrong or right, and how this prevents or repeats it
Evidence: <transcript path:line or file:line>, seen <n> times
Doubt:    what would make this wrong, or "none"

## Looked at, not proposed
- <candidate>: <why it was dropped>
```

Something seen once goes in only if the user stated it as a standing preference. Keep the file readable in five minutes.
