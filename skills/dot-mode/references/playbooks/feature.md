# Feature

1. `/how` on the area to find where the change belongs and what already does something similar. A design with open decisions: `/lock-in` first.
2. State the success criterion as something checkable (a test, a metric, an output).
3. Write the test first when the behaviour is testable.
4. Implement the minimum that passes. No options nobody asked for.
5. Run the suite, lint, and type check. `/blast-radius` before shipping shared code.

Check: the success criterion is shown to hold, with the command that showed it.

After: suggest `/learn <area>` for a short lesson on what changed (the user runs it).
