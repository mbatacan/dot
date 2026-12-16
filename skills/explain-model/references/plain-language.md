# Explaining a model to someone who does not build them

## Shape of the summary

Half a page, in this order:

1. **What it predicts,** and for whom: "the chance a customer cancels in the next 30 days".
2. **How good it is, in their terms:** "Of the 100 customers it flags each week, about 40 cancel. Picking at random, 8 would."
3. **What drives it:** three to five things, grouped and in everyday words, each with its direction.
4. **When not to trust it:** the groups, periods, or situations where it does badly or has little data.
5. **What to do with it:** the action, and who decides.

## One prediction

> **Order 10423: 72% chance of arriving late. A typical order is 20%.**
> Pushing it up: the carrier has been late on most deliveries this week, and it ships on a Friday. Pushing it down: the distance is short.
> Of past orders that scored like this one, about 7 in 10 were late.

## Choosing words

| Instead of | Say |
|---|---|
| Feature importance | What the model pays most attention to |
| SHAP value of +0.14 | Raises the chance by about 14 points. Only if the numbers are in probability units |
| AUC 0.83 | Given one who left and one who stayed, it ranks them correctly 83 times in 100 |
| RMSE 4.2 | Often off by around 4 degrees (check with MAE, and give the range) |
| X causes Y | Customers with X tend to ... / the model links X with ... |
| The model thinks or knows | The model estimates |

- Use counts ("7 in 10"), with the same base each time.
- Give a comparison for every number: a typical case, last year, or the current rule.
- Translate column names. Nobody outside the team knows `avg_txn_amt_30d`.
- State doubt once, plainly, where it affects the decision.

## Test it

Ask someone outside the project to read it and say what they would do next. If they cannot, or they say "so we should change X", rewrite it.
