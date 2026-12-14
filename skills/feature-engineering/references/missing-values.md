# Missing values

Missingness is information. Look at it before choosing a treatment, and let the choice follow the cause. Nothing here is a default to apply blindly.

## Look first (report only)

- Null rate per column, in train and in recent data. A rate that moves over time is a pipeline change, not noise.
- Does missingness track the target, a group, or time? Compare the target rate for null vs non-null rows. A strong relation is a signal, and also a leakage suspect if the field is filled after the outcome.
- Do columns go missing together? Shared patterns usually mean one upstream source.
- How many rows would complete-case analysis lose, and which rows? Dropping rows is a decision with a cost; state the count.

## Options

| Option | Use when | Watch for |
|---|---|---|
| Leave as NaN (HistGradientBoosting, XGBoost, LightGBM handle it) | Tree models; the missing pattern may be informative | Linear models and most sklearn estimators reject NaN |
| Missing indicator + imputation | The missing pattern predicts the target | Indicator of a post-outcome field is leakage |
| Median / most-frequent | Few nulls, missing-at-random plausible | Shrinks variance; fit on train only, inside the `Pipeline` |
| Group-wise or model-based imputation | A related column or group explains the value | Fit on train only; group statistics must not include the row's own label |
| Constant sentinel category (categoricals) | "Unknown" is a real state | Keep it separate from a rare category |
| Drop rows | Very few, and missing at random | Say how many were dropped and why; check they are not a different population |
| Drop column | Mostly null with no signal and no route to get it at serving time | Confirm availability in the serving path first |

## Rules that always apply

- Fit every imputer on the training split only and apply those statistics unchanged to val, test, and serving.
- Never drop rows silently: report the count and the columns involved.
- If values are missing at serving time at a different rate than in training, that is drift; monitor it.

For null-rate checks use `/data-quality`; for the effect on a test, `/stat-test` notes the rows it excluded.
