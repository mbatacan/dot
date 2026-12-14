# dot architecture

Structure comes from `docs/map_out.graph.json` (41 modules, 2 classes, 14 entry points). Most of this repo is Markdown and shell, which the graph does not read, so the links below are from reading the files (inferred). Refresh with `/map-out update`.

## Problem

dot keeps one set of working rules, skills, and agents for data science work, and makes Claude Code, Codex, and OpenCode all read that same set. A new machine is set up by cloning the repo and running `./install.sh`. Done means every tool sees the current skills and rules, with nothing copied by hand: `scripts/check_harnesses.py` passes and `uv run pytest -q` is green.

## Components

What exists and what depends on what. Bright blue is what you run, navy is what the repo holds, pale blue is generated output, dashed is a folder in your home directory that a tool reads.

```mermaid
---
config:
  layout: elk
---
flowchart LR
  subgraph run["What you run"]
    install["install.sh"]:::run
  end
  subgraph repo["The repo"]
    cfg["Rules<br/>claude/CLAUDE.md, rules/"]:::code
    plugin["Plugins<br/>skills/, agents/, hooks/"]:::code
    export["scripts/export_harnesses.py"]:::code
  end
  build[("build/codex<br/>build/opencode")]:::store
  subgraph home["Your home directory"]
    claude["Claude Code<br/>~/.claude"]:::outside
    shared["Shared skills<br/>~/.agents/skills"]:::outside
    others["Codex, OpenCode<br/>~/.codex, ~/.config/opencode"]:::outside
  end
  install -->|runs| export
  cfg -->|rules to flatten| export
  plugin -->|agents to convert| export
  export -->|AGENTS.md, agents| build
  install -->|links rules, plugin| claude
  install -->|links each skill| shared
  build -->|linked per file| others
  classDef run fill:#2563eb,stroke:#93c5fd,color:#ffffff
  classDef code fill:#16264a,stroke:#60a5fa,color:#dbe7ff
  classDef store fill:#bfdbfe,stroke:#60a5fa,color:#0b1220
  classDef outside fill:#0b1220,stroke:#8fb0e8,color:#dbe7ff,stroke-dasharray:4 3
```

- Claude Code reads the repo directly. `~/.claude/CLAUDE.md` and `~/.claude/rules` are symlinks, and the repo is a local plugin marketplace (`.claude-plugin/marketplace.json`) with two plugins: `ds-lifecycle` at the root and `app-dev` in `plugins/app-dev/`. An edit to a skill is live.
- Codex and OpenCode cannot read Claude's formats, so `scripts/export_harnesses.py` flattens `claude/CLAUDE.md` and its `rules/` imports into one `AGENTS.md` and converts each file in `agents/` to Codex TOML and OpenCode Markdown. The output lands in `build/` (gitignored) and each file is symlinked into the tool's home.
- Skills need no conversion. Each skill folder is symlinked into `~/.agents/skills`, which both Codex and OpenCode read.

## One install run

One call of `./install.sh`, in the order the script's five numbered steps run (inferred from `install.sh`).

```mermaid
zenuml
  title One install run
  @Actor You
  install as "install.sh"
  uv
  export as "export_harnesses.py"
  @Database build
  @Database home
  claude
  @Starter(You)
  install.run() {
    install->home: link CLAUDE.md, rules, .vimrc, git hooks
    install->home: copy settings.json if missing
    install->uv: tool install ruff, ty
    opt {
      // Codex or OpenCode is installed
      install->home: link each skill into .agents/skills
      export.main(args) {
        export->build: AGENTS.md, agent files
      }
      install->home: link each built file
    }
    opt {
      // the claude CLI is installed
      claude.marketplace_add(repo)
      claude.plugin_install(ds_lifecycle)
    }
  }
```

The git hooks linked in the first step (`scripts/git-hooks/refresh-install`) rerun `install.sh` after a pull or checkout on `main`, so the generated files in `build/` follow the repo.

## What a skill is

The graph found two classes, both small dataclasses that nothing else subclasses or holds: `Agent` (`scripts/export_harnesses.py:25`, one parsed agent file) and `Report` (`skills/stat-test/scripts/stat_test.py:47`, the printed result of a stat test). A class diagram would say nothing here. The unit a newcomer must know is the skill folder (inferred from `docs/extending.md`):

```mermaid
---
config:
  layout: elk
---
flowchart LR
  skill["skills/NAME/SKILL.md<br/>arguments, steps, output"]:::run
  refs["references/<br/>long checklists"]:::code
  scripts["scripts/<br/>stdlib-only Python"]:::code
  tests["tests/skills/"]:::code
  map["docs/skills-map.md"]:::code
  skill -->|points to| refs
  skill -->|runs| scripts
  tests -->|tests| scripts
  map -->|lists| skill
  classDef run fill:#2563eb,stroke:#93c5fd,color:#ffffff
  classDef code fill:#16264a,stroke:#60a5fa,color:#dbe7ff
```

An agent is one Markdown file in `agents/` with frontmatter (`name`, `description`, `tools`) and a prompt body. A rule is one file in `rules/`, loaded by an `@` import in `claude/CLAUDE.md`.

## Linking one target

What `link()` does for each target path (`install.sh:43`). Nothing is deleted: whatever was at the target moves to `~/.dot-backups/`, and `./install.sh --restore` puts it back. Bright blue is a step, pale blue is an end state.

```mermaid
flowchart LR
  start["link(source, target)"]:::run
  linked{"target already links<br/>to source?"}
  exists{"something at<br/>target?"}
  backup["move it to<br/>~/.dot-backups/STAMP/"]:::run
  ln["symlink target to source,<br/>add target to the manifest"]:::run
  same["no change"]:::ended
  done["linked"]:::ended
  start --> linked
  linked -->|yes| same
  linked -->|no| exists
  exists -->|yes| backup
  exists -->|no| ln
  backup -->|then| ln
  ln -->|done| done
  classDef run fill:#2563eb,stroke:#93c5fd,color:#ffffff
  classDef ended fill:#bfdbfe,stroke:#60a5fa,color:#0b1220
```

## What keeps it honest

| Check | What it guards |
|---|---|
| `tests/test_frontmatter.py` | every `SKILL.md` and agent has valid frontmatter |
| `tests/test_skills_map.py` | every skill and agent appears in `docs/skills-map.md` |
| `tests/test_no_import_hacks.py` | skill scripts import only the stdlib and declared dependencies |
| `tests/test_versions.py` | versions agree across the manifests |
| `tests/scripts/test_harness_exports.py` | the Codex and OpenCode files are generated, never hand-edited |
| `tests/scripts/test_install.py` | install links into the repo and backs up what it replaces |
| `scripts/check_harnesses.py` | on this machine, each tool sees the current skills and rules |

## Reading order

1. `README.md`: what the repo is for and the install steps.
2. `claude/CLAUDE.md`: the global working rules and which `rules/` files they import.
3. `rules/stack.md`: the default tool for each layer.
4. `skills/dot-mode/SKILL.md`: how one task is routed to a playbook.
5. `skills/ds-flow/SKILL.md` and `skills/ds-flow/references/stages.md`: the seven stages of a data science project.
6. `docs/skills-map.md`: every skill and agent, by stage.
7. `skills/eda/SKILL.md`: one small skill, read with its `scripts/`.
8. `install.sh`: the five steps that wire a machine.
9. `scripts/export_harnesses.py`: how rules and agents become Codex and OpenCode files.
10. `docs/extending.md`: where a new skill, agent, or rule goes.

## Run it

```bash
./install.sh
uv run python scripts/check_harnesses.py
uv run pytest -q
uv run ruff check . && uv run ty check
```

`./install.sh --restore` removes the links and puts back what was there. Set `DOT_PLUGINS="app-dev"` to export the web plugin to Codex and OpenCode, and `DOT_PROFILE=work` to add `rules/work.md`.

## Open questions

- `STRUCTURE.md` (written by `/index`) and `docs/skills-map.md` both list every skill. Are both still needed?
- Nothing runs the tests on a pull request. Is a CI gate planned?
