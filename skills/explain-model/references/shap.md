# Using SHAP without fooling yourself

SHAP splits one prediction into a starting point (the average prediction over some comparison rows) plus a push from each input. The pushes add up to the prediction.

## Four choices to make and write down

1. **What is being explained:** the probability, the raw score, or the target's own units. Boosted classifiers give raw scores (log-odds) by default. If the model was trained on the log of the target, the pushes are in log units; explain the final prediction instead if people will read them.
2. **Compared with whom:** the comparison rows set the starting point. Use a sample of training rows that stand for "typical". Compared with all customers and compared with customers who left give different answers, and both can be right.
3. **Which rows:** held-out ones, at least a few hundred for an overall picture.
4. **Which class,** for a classifier. Check the order of `model.classes_`; do not assume.

## Which explainer

| Model | Use |
|---|---|
| XGBoost, LightGBM, CatBoost, random forest | `TreeExplainer` (fast). To explain probabilities it needs comparison rows |
| Linear | `LinearExplainer`, or just the coefficients times the inputs |
| Anything else, or a whole pipeline | `PermutationExplainer` on the predict function. Slower; raise the number of evaluations until the order of inputs settles |
| Neural network | `GradientExplainer`; check the results against a shuffle test |

Explaining the whole pipeline gives pushes for the original columns, which people recognise. Explaining only the last step gives pushes for scaled and encoded ones; add those back up by original column.

## Checks

- **They add up.** Starting point plus pushes equals the model's own prediction, row by row. If not, look at row order, preprocessing, units, and class before blaming the library. Do not switch the check off.
- **They are stable.** Repeat with another comparison sample. If the top five changes, say so.
- **They agree with the shuffle test** on the main inputs.

## What it does not tell you

- **Cause.** A large push means the model uses the input, nothing more.
- **Fairness.** An unused sensitive column can still act through a stand-in such as postcode.
- **Importance when inputs overlap.** Credit is split between columns that say the same thing. Group them.
- **What to change.** "Raise X to lower the risk" needs an experiment.

## Plots

| Question | Plot |
|---|---|
| What matters overall? | Bar of average size of push |
| Which way does each input push? | Beeswarm. Good for data people, hard for everyone else |
| How does one input behave? | Scatter of the input against its push |
| Why this prediction? | Waterfall, cut to the top few |
