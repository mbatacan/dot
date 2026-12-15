# Bad code

Rule ids are stable. Cite them in proposals. Each finding is a fix with the rule behind it; a fix that changes behaviour goes in as a question.

**Fails quietly** (`~/.claude/CLAUDE.md` section 5)
- B1 A bare `except`, or a `try/except` that returns a default or passes. Let it raise, or catch the one error and say why.
- B2 A fallback path or default value that hides a failed call, import, or config.
- B3 A rows-dropping step with no count logged or returned.

**Wrong or risky**
- B4 SQL built from f-strings or concatenation with outside input. Use bind parameters (`rules/sql.md`).
- B5 A mutable default argument, or module-level state that tests and callers share.
- B6 A fit on data that includes validation or test rows, or a split made after scaling or imputing (`rules/ml.md`).
- B7 Feature logic copied between training and serving.
- B8 A secret, token, or absolute local path in code or a notebook cell.
- B9 `sys.path` edits, `os.chdir`, or `from __future__` imports (`rules/python.md`).

**Hard to change**
- B10 Logic copied in two or more places. Move it to one function.
- B11 A function doing several jobs, or with more than about five arguments, where splitting makes each testable.
- B12 A magic number that is a threshold, seed, path, or table name. It belongs in config.
- B13 A missing type hint or return annotation, or a docstring that contradicts the code.
- B14 A test that asserts nothing about behaviour, or passes whatever the code does.
