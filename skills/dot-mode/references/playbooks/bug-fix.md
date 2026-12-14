# Bug fix

1. Reproduce it with a failing test or a command that shows the wrong output.
2. Find the root cause, not the line that hides it. `/why` if the odd code has history.
3. Fix the cause. Smallest diff; no adjacent cleanup.
4. Re-run the reproduction and the suite.
5. `/blast-radius` if the fix is in shared code.

Check: the test failed before and passes now. If it cannot be reproduced, say so; do not patch blind.

After: suggest `/learn <area>` for a short lesson on what changed (the user runs it).
