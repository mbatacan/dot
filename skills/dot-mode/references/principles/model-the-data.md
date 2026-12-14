# Model the data

Before logic, state the shape of the data.

- One row per what (the grain), the key, and the columns that matter.
- Where the time boundary is, and what is known at prediction time.
- Put that in a type, schema, or docstring so the code cannot drift from it.

Rules behind it: `rules/sql.md` (grain first) and `rules/ml.md` (split first).
