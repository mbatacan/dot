# Refactor

1. Run the tests first; they must be green. If coverage is thin, add a characterization test before touching code.
2. Change structure only. Behaviour, outputs, and formats stay identical.
3. Keep steps small; run the tests after each.
4. `/blast-radius` for renamed or moved public names, generated copies, and docs.

Check: tests green before and after, and the diff contains no behaviour change.
