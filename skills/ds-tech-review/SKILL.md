---
name: ds-tech-review
description: >-
  Review an analysis's scientific/analytical validity — is the question well-posed, is the metric
  the right proxy, statistical validity, confounds, and whether the conclusion actually follows
  from the evidence. Complements /review and /ml-review, which cover code, not conclusions. Usage:
  /ds-tech-review <notebook-or-report-path>
---

Review the analytical validity of: $ARGUMENTS

No argument: review the notebook or report changed on this branch, else the one last discussed. If there are several, ask which.

Examples:
- `/ds-tech-review`
- `/ds-tech-review notebooks/pricing_test_readout.ipynb`

Read the full analysis (notebook, report, or writeup) before reviewing — including the code that produced any numbers cited, since a review of conclusions requires checking they actually follow from what was computed, not just what's claimed in prose.

## Checklist

Work through `references/checklist.md`: is the question well-posed, is the metric the right proxy for the decision, statistical validity (sample size, CIs, multiple comparisons, randomization unit), confounds, and claim-vs-evidence.

This is deliberately **not** a code-quality or ML-hygiene review — for those, use `/review` or `/ml-review`. An analysis can have clean code and still reach a conclusion its evidence doesn't support; that's what this skill exists to catch.

## Step 1: Restate the claim

Before reviewing, restate the analysis's central claim in one sentence, in its actual strength ("X causes Y" vs. "X correlates with Y" vs. "X and Y moved together in this sample"). If the writeup's stated conclusion is stronger than what the restated claim supports, that's the review's headline finding.

## Step 2: Check the claim against the evidence

For each piece of evidence offered, ask: does this actually support the stated claim, or something weaker? Common gaps: a correlation presented as causal, a single-sample pattern generalized to a population, a proxy metric treated as the outcome itself.

## Step 3: Report

### Summary
The restated claim, and whether the evidence supports it as stated.

### Must Address
Places where the conclusion outruns the evidence, or a confound/selection bias isn't ruled out. Quote the specific claim and the specific gap.

### Should Address
Missing caveats, unreported uncertainty, metric choice questions that don't invalidate the conclusion but weaken confidence in it.

### Nice to Have
Presentation/clarity suggestions that don't affect validity.

### Positive Observations
What's genuinely well-supported or well-caveated already.

Be specific: quote the exact claim and the exact evidence (or absence of it), not a general impression.

## Definition of done

1. The restated central claim is one sentence and states its strength (causal, correlational, descriptive).
2. Every finding quotes the claim text and names the cell, line, or figure it came from.
3. Each number cited in a finding was traced to the code that produced it.
4. The decision the metric is a proxy for is named, with the gap stated.
5. Sample sizes are listed for each group in the claim.
6. Confounds considered are listed with a verdict (ruled out, not ruled out, not checkable).
7. Findings are sorted into Must, Should, and Nice with none unsorted.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun, then report one line of pass or fail with its evidence, plus anything not verified.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 5 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
