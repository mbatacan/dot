---
name: capture
description: >-
  Turn a job you repeat into a playbook an agent can run without you: interview you, write its
  SKILL.md with a Definition of done, and save reusable pieces to a files/ toolbox. Usage:
  /capture <job in one line> | /capture done <job> | /capture save <file> <job>
disable-model-invocation: true
---

Capture this job: $ARGUMENTS

No argument: capture the job just done in this conversation. Say the one-line description you inferred, then start the interview.

Examples:
- `/capture`
- `/capture weekly churn refresh`
- `/capture done weekly-churn-refresh`
- `/capture save scripts/pull_orders.sql weekly-churn-refresh`

Parse the arguments in prose: the word `done` as the first token means write the Definition of done for the named job; the word `save` means save a reusable file for the named job; anything else is the one-line description of a new job.

| Mode | Do | Read |
|---|---|---|
| a job description | Interview, then write the job's `SKILL.md` | `references/interview.md` |
| `done <job>` | Add or rewrite the job's Definition of done, and run it | `references/definition-of-done.md` |
| `save <file> <job>` | Put a reusable file in the job's toolbox | `references/toolbox.md` |

Captured jobs go in `~/.claude/skills/<job>/` by default, or `<repo>/.claude/skills/<job>/` when the job belongs to one repo. They stay out of dot; promote one by hand per `docs/extending.md` if it is general.

Reply: the file written and its path, then what was not verified.
