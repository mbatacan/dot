# Features

1. `/feature-engineering <path> target=<col>`. For what to tune, read `skills/feature-engineering/references/techniques.md`, `skills/feature-engineering/references/feature-audit.md`, and `skills/feature-engineering/references/missing-values.md`.
2. For each feature, state what is known at prediction time (`skills/dot-mode/references/principles/model-the-data.md`). Drop what is not.
3. Fit imputers, scalers, and encoders on train only, inside a `Pipeline`.
4. `/drift-check` an early against a late training window; unstable features break after deploy.
5. Run the ablation once and keep only features that earn their cost.
6. `/ml-review` for leakage and train/serve skew.

Check: the leakage scan is clean, the Pipeline is fit on train only, and each kept feature helped in the ablation.
