---
name: model-test
description: >-
  Write pytest tests for how a trained model behaves: input and output contract, determinism, expected
  direction of effects, no leaked inputs, and a minimum score. You choose the tests this model needs.
  Usage: /model-test <module.path> [predict_fn=<name>]
---

Test the model at: $ARGUMENTS

No argument: use the module that defines the project's predict function (search for `def predict`). If there are several, ask which.

Examples:
- `/model-test`
- `/model-test churn.scoring.predict`
- `/model-test churn.scoring.predict predict_fn=score_batch`

The first token is the importable module; `predict_fn=<name>` names the function (default `predict`).

This tests the model's behaviour. `/test` covers general code, and `/ml-review` covers the training pipeline.

## Start from how it could fail

Read the predict code and the model's purpose. Then list the ways a wrong model could reach users without anyone noticing. Each one is a candidate test. A test earns its place if a plausible bug would make it fail.

## What to cover

- **Contract:** one output per input row, in the same order, with the right type and range, and no NaN. Include the inputs production sends: one row, a null, an unseen category, columns in another order, a missing column.
- **Same in, same out:** two calls agree. A row scored alone matches the same row scored in a batch.
- **Direction:** what the domain says must hold, such as "more income never lowers approval". Ask the user or take it from the spec.
- **No change:** inputs that must not matter (an id, letter case, row order) do not.
- **No leaked inputs:** the input columns hold nothing known only after the prediction. Check against the `/feature-engineering` spec.
- **Minimum score:** the metric on a fixed held-out set stays above an agreed floor. Ask for the floor; use a set other than the locked test set.
- **Saved model:** loading it from disk gives the same predictions as before saving.

Use real rows as input, from a small committed fixture with no personal data. Name the property in the test name, so a failure reads as a sentence.

## Prove the tests work

Break the model on purpose (shuffle a column, flip a sign, return a constant) and confirm that a test fails. Then run the suite. A failing determinism test usually means unseeded randomness: find it and fix it there.

## Report

The properties covered, the ones judged not to apply and why, any question left for the user (a floor, a direction), and where the file is.

## Definition of done

1. `uv run pytest <file> -v` passes with no skipped test.
2. Contract, determinism, direction, leaked inputs, and minimum score are each tested, or listed as not applicable with a reason.
3. At least one deliberate break of the model made a test fail, and the output is shown.
4. The minimum score came from the user or the spec, with its source stated.
5. The fixture holds real-shaped rows and no personal data.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun. In the reply, say in one line how many passed, and name only those that failed or could not be checked.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 5 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
