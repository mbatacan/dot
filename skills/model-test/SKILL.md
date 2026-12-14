---
name: model-test
description: >-
  Scaffold pytest tests for a trained model's behavior — schema/dtype contract on predict(),
  determinism, invariance/directional expectations, a no-leakage assertion, and a
  minimum-performance regression gate. Usage: /model-test <module.path> [predict_fn=<name>]
---

Test the model at: $ARGUMENTS

No argument: use the module that defines the project's predict function (search for `def predict`). If there are several, ask which.

Examples:
- `/model-test`
- `/model-test churn.scoring.predict`
- `/model-test churn.scoring.predict predict_fn=score_batch`

This tests the **model's behavior**, not the training code — complements `/test` (which covers general code) and `/ml-review` (which covers the training pipeline for leakage/split hygiene).

## Step 1: Generate the scaffold

```bash
uv run --project "${CLAUDE_PLUGIN_ROOT}" python "${CLAUDE_PLUGIN_ROOT}/skills/model-test/scripts/generate_model_tests.py" <module.path> [--predict-fn <name>] [--out <path>]
```

This writes a test file with the shape/dtype contract and determinism tests filled in, plus four `TODO`/`@pytest.mark.skip` stubs the script can't complete without domain knowledge:
- `sample_input` fixture — needs a real representative input
- minimum-performance regression gate — needs the agreed threshold and a fixed held-out set
- an invariance/directional-expectation test — needs a domain-specific property (e.g. "raising income shouldn't lower approval probability")
- a no-leakage-features-in-input-schema assertion — cross-check against `/feature-engineering`'s leakage scan output for this model

## Step 2: Fill in the TODOs

Don't leave the skipped tests skipped — that defeats the point. Work with the user to fill in:
- A real `sample_input` (or a fixture loading one from a fixtures file)
- The actual minimum-performance threshold (ask what floor is acceptable — don't invent one)
- Any invariance property specific to this model's domain (delete the stub if genuinely none applies, but say so explicitly rather than leaving a silently-skipped test)
- The leakage assertion, using the feature list from `/feature-engineering`'s scan

## Step 3: Run and verify

```bash
uv run pytest <generated-test-file> -v
```

All non-skipped tests must pass before considering this done. A failing determinism test usually means unseeded randomness somewhere in the model or its preprocessing — track it down rather than loosening the assertion.

## Step 4: Report

Which tests pass, which TODOs were filled in vs. explicitly judged not applicable (and why), and the file's final location.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 5 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
