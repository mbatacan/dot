---
name: map-out
description: >-
  Map a repo you are new to as one Markdown doc with UML diagrams (component, sequence, class,
  activity or state) drawn in Mermaid, each label a real path, plus a reading order and open
  questions. A script reads the repo's structure first, so the diagrams start from facts. Usage:
  /map-out [repo path] | /map-out update
disable-model-invocation: true
---

Write `docs/map_out.md` for a repo, so someone new can see its parts, how a run moves through them, and where to start reading. The first token is `update` or the repo path. Diagram rules and a skeleton for each are in `references/diagrams.md` (in this skill's folder). Read it before drawing.

No argument: map the current repo. If `docs/map_out.md` already exists, do `update` instead.

Examples:
- `/map-out`
- `/map-out ~/git/other-repo`
- `/map-out update`

The graph script is `scripts/repo_graph.py` in this skill's folder: `${CLAUDE_PLUGIN_ROOT}/skills/map-out` under Claude Code, or the folder this file is in (the plugin root, for `--project`, is two folders up). It reads every tracked Python file, with no model involved, and writes `docs/map_out.graph.json`: all files, each module's imports, classes (bases, public methods), public functions, entry points, and the most-imported files.

```bash
uv run --project "${CLAUDE_PLUGIN_ROOT}" python "${CLAUDE_PLUGIN_ROOT}/skills/map-out/scripts/repo_graph.py" --repo . [--check]
```

## `/map-out [repo path]`

1. **Run the graph script, then read.** The graph gives the structure; read for the meaning: the README, `CLAUDE.md`/`AGENTS.md`, `docs/`, the manifests (`pyproject.toml`, `databricks.yml`, CI files), and the entry points (`__main__`, CLI scripts, jobs). Follow the main run from an entry point in the graph to its output. Start reading at the most-imported files.
2. **Write the doc**, in this order, titled `# <repo> architecture` (it is the repo's documentation, so no "map" in titles). Each diagram gets one sentence above it saying what it shows.
   - **Problem**: 2 to 3 sentences on what the repo is for and what done looks like, from the README or `docs/ml_spec.md`.
   - **Component diagram**: the packages, jobs, stores, and outside services, and what depends on what. Stores and outputs carry their real location (table, path, registry name).
   - **Sequence diagram**: the main run, step by step. One per entry point that matters (train, score, deploy); most repos need one or two.
   - **Class diagram**: the classes and data types a newcomer must know and how they relate.
   - **Activity or state diagram**: the pipeline's branches, or the states something moves through (a job, a model version, an order).
   - **Reading order**: 5 to 10 files, each with one line on why it comes next.
   - **Run it**: setup and the two or three commands people use. Env vars by name only, never a value.
   - **Open questions**: what the code and docs do not explain. Use the `/why` steps first; ask rather than guess.
3. **Draw from the graph.** Imports, classes, bases, and entry points in a diagram come from `map_out.graph.json`. Anything you add from reading (a call order, a store, an outside service, non-Python code) is marked `(inferred)` in the sentence above the diagram.
4. **Leave out what is not there.** A repo with no classes worth showing gets a line saying so in place of the class diagram; the same for state. Never invent a part to fill a diagram.
5. **Check it.** Run the `/docs drift` steps on `docs/map_out.md`: every path, symbol, and table named in the doc or a diagram label exists. Then preview it (step 6).
6. **Preview it.** If the repo has no `zensical.toml`, copy `site/` from this skill's folder into the repo root (`zensical.toml`, `docs/stylesheets/map.css`, `docs/javascripts/mermaid.mjs`), set `site_name` to `<repo> docs`, and tell the user to add `site/` to `.gitignore`. If it has one, ask before changing it. Then serve the docs and open `map_out/`:

   ```bash
   uv run --no-project --python 3.12 --with zensical zensical serve
   ```

   Fix any diagram that does not draw, and any line that runs through a label or a node.

Report: the problem in one line, the components, the diagrams drawn and any left out with the reason, and the open questions.

## `/map-out update`

Run the graph script with `--check`. It lists the modules whose imports, classes, or functions changed since the map, or prints "up to date". Re-read those modules, redraw only the diagrams they appear in, run the `/docs drift` steps on the doc, then run the script without `--check` to refresh the graph.

## Rules

- This doc is the repo's architecture doc. If `docs/architecture.md` exists, fold what is still true into the map and ask before deleting it.
- No dates or change logs in the doc; git keeps those.
- Commit only when asked.

Next: `/learn <area>` to study one part of the map.
