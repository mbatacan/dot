# Data prep

1. `/data-pipeline` if the data comes from a pipeline you are building or changing.
2. `/data-quality <path> key=<col>`: state the grain, prove the key is unique, read null rates and dtypes.
3. Lock the split (time or group based) and the test set. This is the user's call; nothing reads the test set after.
4. On the train split only: `/eda <path> target=<col>`, then `/stat-test distribution` and `correlate`.
5. `/data-clean` into a module with tests, not notebook edits.
6. `/sql-review` for any SQL that builds the dataset.
7. Watch for: label noise, duplicates across the split, rows that leak the target, a split that ignores time or groups.

Check: the key is proven unique, the split was fixed before any exploration that drives a decision, and cleaning lives in a tested module.
