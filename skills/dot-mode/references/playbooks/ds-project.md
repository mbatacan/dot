# DS project, end to end

Most DS work follows one path. This playbook routes each stage to a playbook and the skills behind it; details live in `skills/ds-flow/references/stages.md`.

1. `/ds-flow status`. With no `docs/ml_spec.md`, run `/ds-ml-planning` first. Resume at the stage it reports. If the repo does not follow `skills/ds-flow/references/project-layout.md`, scaffold a new one from it (`/uv-setup`, `/setup-precommit`), or run `/tidy` on an existing one to get the gap list.
2. Frame: the decision, the metric, the label, the split, the baseline to beat (`stages.md` section 1).
3. Data: `data-prep.md`. The split is locked here.
4. Features: `features.md`.
5. Model and evaluate: `model-hillclimb.md`, then `eval.md`. Reply with a number only after `skills/model-eval/references/metric-checklist.md`.
6. Deploy: `deploy.md`.
7. Operate: `monitor-drift.md`.
8. At each boundary, check the stage's exit checkpoint in the spec and log decisions per `skills/ds-flow/references/decision-log.md`. Loop back where `stages.md` says to.

Check: `/ds-flow status` shows the current stage's checkpoint met, with the command that showed it.
