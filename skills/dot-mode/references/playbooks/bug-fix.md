# Bug fix

1. Get one command that fails because of this bug, before forming a theory: a failing test, a query, or a script that shows the wrong number. It must show what the user saw, give the same answer each run, and finish in seconds. For a flaky bug, raise how often it fails until you can work with it.
2. Shrink it. Cut rows, columns, config, and steps one at a time, rerunning after each cut, until everything left is needed for the failure. For a wrong number, compare the good and bad versions stage by stage (rows, joins, features, predictions) to find the first place they differ.
3. List three to five possible causes, likeliest first, each with what you would see if it were true. Show the list; the user may know which to rule out. Then test them one at a time, changing one thing each time. `/why` if the odd code has history.
4. Fix the cause, not the line that hides it. Smallest diff; no adjacent cleanup.
5. Turn the shrunk case into a test, see it fail without the fix and pass with it. Then rerun the original case and the suite.
6. Remove debug output. `/blast-radius` if the fix is in shared code.

Check: the same command failed before and passes now. If it cannot be reproduced, say what you tried and what you need; do not patch blind.

After: suggest `/learn <area>` for a short lesson on what changed (the user runs it).
