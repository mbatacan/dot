# Validation that looks like real use

A validation score is only useful if the validation rows differ from the training rows the way new rows will. Shared by `/ds-ml-planning`, `/model-dev`, `/model-eval`, and `/forecast`.

## Start here: how does a new row arrive?

| New rows are... | Split | Example |
|---|---|---|
| Like the old ones, in no special order | Random, stratified if a class is rare | Scanned forms from the same source |
| Later in time | By time: train on the past, validate on what follows | Next month's churn |
| From someone or something new | By group: no customer, patient, machine, or site in both | A model sold to a new hospital |
| Later **and** from something new | Both: later dates, for groups left out of training | New machines installed next year |
| From a known group, later | By time, with every group in both | Same stores, next quarter |

Mixed traffic (80% known customers, 20% new) needs two scores, one for each, not one blended number.

A random split of grouped or time-ordered data gives a score that looks better than it will be. If a random split scores much higher than a split that matches use, the gap is what the model memorized.

## Then make it match

- **Delay:** leave a gap between training and validation as long as it takes for labels and data to arrive.
- **What is known:** rebuild each input as it stood at prediction time, not as the table looks today. Values corrected later are a common hidden leak.
- **Mix:** same share of classes, regions, and device types as live traffic. If you balanced the training data, leave validation alone.
- **Missing data:** live data has gaps and late feeds. Score again with them added.
- **Near-copies:** the same event recorded twice, or readings seconds apart, must fall on one side.
- **Size:** enough rows of the rare outcome to tell models apart. With 20 positives, most gaps are noise.

## Check that you succeeded

1. **Can a model tell the two apart?** Train a quick classifier to separate training rows from recent live rows. At 0.5 AUC they look the same. Well above, see which inputs give it away: either the split is wrong or the world has moved.
2. **Every row gets a prediction.** Run the whole pipeline on a small recent batch, with only the inputs and history live use would have. Rows out must equal rows in. Pipelines that build lags often drop rows without saying so. Keep this as a test.
3. **Shuffle the target.** The score should fall to chance. If not, something leaks.
4. **Afterwards:** compare the validation score with the first live score. A gap means this page was not followed somewhere; find where.

## Choosing is not judging

Every choice made on the validation set uses it up a little. Tune on validation or inner folds, and read the test set once at the end.
