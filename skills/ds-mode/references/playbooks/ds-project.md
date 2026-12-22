# DS project, end to end

Most DS work follows one path. This playbook routes each stage to a playbook and the skills behind it; details live in `skills/ds-flow/references/stages.md`.

For one idea to test ("do these features improve the model"), first write it as one sentence with the result that would change the decision, then list the stages it needs, each with its done check from the stage's exit checkpoint in `skills/ds-flow/references/stages.md`. Show that list, then run the stages in order. Skip a stage only by saying why.

1. `/ds-flow status`. With no `docs/ml_spec.md`, run `/ds-ml-planning` first. Resume at the stage it reports. If the repo does not follow `skills/ds-flow/references/project-layout.md`, scaffold a new one from it (`/uv-setup`, `/setup-precommit`), or run `/clean repo` on an existing one to get the gap list.
2. Frame: the decision, the metric, the label, the split, the baseline to beat (`skills/ds-flow/references/stages.md` section 1).
3. Data: `data-prep.md`. The split is locked here.
4. Features: `features.md`.
5. Model and evaluate: `model-hillclimb.md`, then `eval.md`. Reply with a number only after `skills/model-eval/references/metric-checklist.md`.
6. Deploy: `deploy.md`.
7. Operate: `monitor-drift.md`.
8. At each boundary, check the stage's exit checkpoint in the spec and log decisions per `skills/ds-flow/references/decision-log.md`. Loop back where `skills/ds-flow/references/stages.md` says to.

Check: `/ds-flow status` shows the current stage's checkpoint met, with the command that showed it.
