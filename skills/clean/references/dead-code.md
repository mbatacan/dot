# Dead code

Rule ids are stable. Cite them in proposals. Count callers across the whole repo, not the file: source, tests, scripts, configs, notebooks, docs, `pyproject.toml` entry points, and CI.

- D1 A function, class, or constant nothing calls. A test that is its only caller does not count: remove both.
- D2 A module nothing imports and no script or entry point runs.
- D3 An unreachable branch: after a `return` or `raise`, behind a condition that is always false, or for a state the schema forbids.
- D4 A parameter, option, or flag nobody passes or reads ("for future use").
- D5 A config key no code reads, or a code path reading a key no config sets.
- D6 A column or feature built and never used downstream.
- D7 An unused import, variable, or argument (ruff finds these).
- D8 Commented-out code. Delete it; git has it.
- D9 A file, script, notebook, or doc for something that no longer exists.
- D10 A compatibility shim or deprecation path whose old callers are gone.

Before cutting, search for dynamic use: `getattr`, string names in config, plugin or CLI registration, notebook cells, other repos. Dynamic use you cannot rule out goes in as a question. Cut the leaves first, so each removal leaves the tests green.
