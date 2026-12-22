# Skills map

How the skills and agents fit the data science lifecycle (the seven stages in
`skills/ds-flow/references/stages.md`). Solid arrows are the usual order; dotted arrows are
"loop back here when". Utilities and the web plugin sit outside the lifecycle.

```mermaid
flowchart LR
  subgraph S1["1 Frame"]
    ds-ml-planning
    experiment
    ml-planner([ml-planner])
  end
  subgraph S2["2 Data"]
    data-pipeline
    data-quality
    data-clean
    sql-review
    data-engineer([data-engineer])
    sql-reviewer([sql-reviewer])
  end
  subgraph S3["3 Features"]
    eda
    feature-engineering
    data-scientist([data-scientist])
  end
  subgraph S4["4 Model"]
    model-dev
    forecast
    model-toolbelt
    train
    mlflow-compare
    ml-engineer([ml-engineer])
  end
  subgraph S5["5 Evaluate"]
    model-eval
    explain-model
    stat-test
    model-test
    ml-review
    ml-reviewer([ml-reviewer])
  end
  subgraph S6["6 Deploy"]
    ml-architect
    deploy
    k8s-deploy
    mlops-engineer([mlops-engineer])
    deploy-check([deploy-check])
    ci-setup([ci-setup])
    security-reviewer([security-reviewer])
  end
  subgraph S7["7 Operate"]
    drift-check
    experiment-analyst([experiment-analyst])
  end

  S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7
  S5 -.->|leakage or skew| S3
  S7 -.->|drift, label noise| S2
  S7 -.->|calibration decay| S4
  ds-flow{{"ds-flow: stage and next step"}} -.-> S1
  huddle{{"huddle: hands stages to workers"}} -.-> S1
```

Rounded boxes are agents; the rest are skills.

## Used from several stages

| Skill | Where it shows up |
|---|---|
| `ds-flow` | Tracks the stage and next step in `docs/ml_spec.md` |
| `ds-mode` | Index from "I have X, I want Y" to the data science playbook and guide; `dot-mode` hands DS work to it |
| `stat-test` | Features (correlate), Model (models), Evaluate (groups, models), EDA readouts |
| `forecast` | Data (gaps and filling), Features, Model, Evaluate for anything over time |
| `experiment` | Frame (plan a test), and analysis work where the claim is about cause |
| `model-eval` | Evaluate, and Operate once labels mature |
| `ml-review`, `ds-tech-review`, `review` | Review of ML code and methodology, general review |
| `clean notebook` | Before sharing a notebook |

## Utilities (outside the lifecycle)

`lint`, `test`, `uv-setup`, `setup-precommit`, `pr-description`, `docs`, `index`,
`wait-for-reset`, the `dot-mode` task router, `clean` (prose, code, docs, notebook, repo, and agent-instruction cleanup), `release`, the general helpers `how`, `why`, `blast-radius`, `dream`, `ketchup`, `project-update`, `reframe`, and `capture`, the learning and decision helpers `learn`, `map-out`, `lock-in`, `tap-in`, and `wtf`, and the `pr-reviewer` and `test-runner` agents.

## Where each harness gets them

| Harness | Skills | Agents | Instructions |
|---|---|---|---|
| Claude Code | plugin `ds-lifecycle` (marketplace `dot`) | plugin agents | `~/.claude/CLAUDE.md` plus `rules/` |
| Codex | `~/.agents/skills/<name>` links into the repo | generated into `build/codex`, linked | generated `AGENTS.md` |
| OpenCode | `~/.agents/skills/<name>` (shared with Codex) | generated into `build/opencode`, linked | generated `AGENTS.md` |

`STRUCTURE.md` (from `/index`) is the exhaustive list; this page is the map.
