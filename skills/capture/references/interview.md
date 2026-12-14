# Interview

Ask one question at a time and wait for the answer. Write nothing until you have asked at least eight and the user says they are done.

Cover all of this:
- what triggers the job, and how often
- the inputs, and exactly where each one lives
- the steps in the order the user really does them
- every decision they make, and the rule behind it
- what they check before calling it finished
- the edge cases that went wrong before
- the tone or standard the result has to hit
- what a bad version looks like
- last: personal (`~/.claude/skills/`) or tied to one repo (`.claude/skills/`)

When you could run the job without them, create `<job>/SKILL.md` with frontmatter (`name` same as the folder, lowercase and hyphens; a `description`) and these sections: Purpose (one line), When to use this, Inputs, Steps (numbered, plain language), Decisions (if X then Y), Definition of done (write it per `definition-of-done.md`), Edge cases.

Then show the whole file and ask two questions: what did you get wrong, and what did I forget to tell you.
