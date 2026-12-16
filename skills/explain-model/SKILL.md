---
name: explain-model
description: >-
  Explain what a trained model does and why it gave a prediction, checked and in words a stakeholder can
  use: what it relies on, which way each input pushes, single cases, and what not to claim. Usage:
  /explain-model <model-or-module> [row=<id>] [audience=<who>]
---

Explain: $ARGUMENTS

No argument: explain the model the conversation is about, else the chosen run in `docs/ml_spec.md`, for a stakeholder who does not build models. If neither names a model, ask.

Examples:
- `/explain-model`
- `/explain-model models/churn.pkl audience=support managers`
- `/explain-model models/churn.pkl row=10423`

`row=` explains one prediction. `audience=` sets the wording. This is a guide, not a script: choose the method that fits the model and the question. Loading a pickle or joblib file can run code, so load only files from a source the user trusts.

## 1. Who is asking, and why

| They ask | Give them |
|---|---|
| Can I trust it? | What it relies on, where it fails, how it compares with a simple rule |
| Why this one? | The few inputs that moved this prediction most, against a typical case |
| What should I change? | **Not this.** An explanation shows what the model uses, not what causes the result. Point to `/experiment` |
| Is it fair? | Error rates by group from `/model-eval slice=`. An explanation cannot show fairness |

If `/model-eval` has not been run, do it first. There is no point explaining a model that is wrong.

## 2. What it relies on

Use two methods that work differently, and trust what they agree on:

- **Shuffle test** (permutation importance) on held-out data: how much worse the score gets when one input is scrambled.
- **Contributions** (SHAP): how far each input pushed each prediction. Setup, checks, and traps: `references/shap.md`.

For a linear model or a small tree, read the model itself. For a forecast, also show the split between trend, cycle, and other inputs, and how much rests on the most recent values.

Inputs that carry the same information share the credit, so each looks weak alone. Find them first, and report them as a group ("recent spending", not five columns).

## 3. Which way, and where it bends

Plot the prediction against each of the top few inputs. Look for thresholds, flat stretches, effects that flip between groups, and odd behaviour where data is thin. Ask whether each direction makes sense to someone who knows the subject. One that does not is a finding: a leak, a data problem, or something new.

## 4. Single cases

Choose cases by a rule you state, never by which look good: one typical, one near the decision line, the biggest miss in each direction, and any the user asked for. For each, give the prediction, the typical prediction, the three or four inputs that made the difference, and whether similar past cases turned out the same.

## 5. Put it in words

Write for the reader, using `references/plain-language.md`: what the model predicts, how good it is in their units, what drives it, when not to rely on it, and what to do with it. Leave out the method names unless asked. Keep one chart, perhaps two.

## Definition of done

1. The audience and their question are named.
2. The rows explained are held out from training, and how they were chosen is stated.
3. Contributions add up to the model's prediction for every row checked, within a stated tolerance, or the method does not use them.
4. Two methods were compared, and inputs they disagree on are named.
5. Inputs that carry the same information are reported as a group.
6. Units are stated (probability, log, or the target's own), and no log-scale number is shown as if it were a real one.
7. Single cases were chosen by a stated rule, and include a miss.
8. No sentence says or implies that an input causes the result.
9. The summary reads without knowing any method name.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun. In the reply, say in one line how many passed, and name only those that failed or could not be checked.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 5 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
