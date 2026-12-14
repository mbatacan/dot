# Code slop

Run `/trim` for the cuts (comment restates the next line, docstring longer than the code, single-use helper, swallowed error, convoluted name). Also look for:

- C1 A comment that narrates a step ("now we load the data"). Delete it.
- C2 Commented-out code. Delete it; git has it.
- C3 A workaround branch with no reason given. Ask what failure it covers, then keep with a one-line why or remove.
- C4 An option, parameter, or flag nobody uses ("for future use").
- C5 A docstring that repeats the signature.
- C6 A TODO with no owner or condition.
- C7 A try/except that returns a default. Let it raise (`~/.claude/CLAUDE.md` section 5).
