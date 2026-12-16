---
name: project-update
description: >-
  Write a weekly update across projects, or one project's update for a manager or stakeholder, from huddle
  task lists, project specs, and merged work. Grouped by project, in plain words, as text the user pastes
  or types in themselves; posts nothing. Usage: /project-update [week] [since=<date>] | /project-update <project>
---

Write an update: $ARGUMENTS

No argument: `week`.

Examples:
- `/project-update`
- `/project-update week since=2026-03-02`
- `/project-update churn model`

`week` covers every project, from the last saved weekly update, or the last 7 days if there is none. Anything else is a project name: its whole picture so far, for someone who has not followed it.

This skill writes text. It never opens, posts to, or changes a ticket tracker, chat, email, or document, even when a tool for it is connected.

## 1. Know the projects

`~/.huddle/projects.md` says which repos make up each project, what the project is for, and who reads its updates:

| Project | Repos (absolute paths) | Goal, in one line | Readers |
|---|---|---|---|

If it is missing, or a folder in `~/.huddle/` with a `queue.md` is not in it, propose the rows and ask once, then save the answer. A project can have several repos, and work with no repo at all.

## 2. Gather

Read only. For each project:

- **Huddle:** `~/.huddle/<repo>/queue.md` for state, finish date, and note, then the `plan.md` of tasks in the period for goals and decisions.
- **Spec:** `docs/ml_spec.md` for the stage, the metric, the baseline, and the decision log.
- **Other finished work:** the user's own merged PRs, or their commits on the default branch when there is no PR. Skip what a huddle task already covers.
- **The last update** in `~/.huddle/updates/`: what it said would come next, and what was blocked.

Then ask one question: what happened that is not in the files, such as meetings, requests, or findings shared in person? Data science work often leaves no commit. If nobody can answer now, write the draft and leave the question at the end.

## 3. Write

Use `references/format.md`. What makes an update useful:

- **Results over activity.** "The new features cut the average error from 2.6 to 2.3" says more than "worked on features". Merge small tasks into the result they served.
- **A number needs its comparison:** against the baseline, the last version, or the target, on the same data. Copy it from the file that holds it, and never round it into something better. With no comparison, or doubt about how it was measured, keep it out of the text and ask.
- **A negative result is a result.** Say what was ruled out and what that saves.
- **Say how sure it is.** A validation score is not a live result, and a difference inside the noise is not an improvement.
- **Follow up on last time.** Anything promised last time is done, still open, or dropped with a reason.
- **A missing fact is a question to the user,** never a guess. No estimate of progress or finish date unless the user gave it.

Leave out branch names, file names, tool names, and missing ticket numbers. Run the draft against `/clean prose`.

## 4. Hand over

Show the draft. Below it, apart from the text to paste, list where each number and claim came from, then at most 4 questions, the ones whose answers would change the text first. Fold the one about work outside the files into these. Once the user is happy, save it to `~/.huddle/updates/<date>-week.md` or `<date>-<project>.md`, so the next one can follow up on it. These files can hold private work: they never go into a repo.

## Definition of done

1. Every number has a comparison and a source the user can open.
2. Every item from the last update is accounted for.
3. No work is counted twice, and nothing outside the period is presented as new.
4. A manager outside the team could read it without asking what a term means.
5. Gaps are listed as questions, not filled in.
6. Nothing was posted or changed outside `~/.huddle/projects.md` and `~/.huddle/updates/`.
