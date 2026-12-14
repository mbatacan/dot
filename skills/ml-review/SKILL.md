---
name: ml-review
description: >-
  ML-specific code review — data leakage, reproducibility, split hygiene, metric choice,
  eval-on-train bugs, random seeds. Complements the general /review skill. Usage: /ml-review
  <path-or-glob>
---

Perform an ML-specific code review of: $ARGUMENTS

No argument: review the ML files written or modified in this session, else those changed on this branch.

Examples:
- `/ml-review`
- `/ml-review src/churn/training/`
- `/ml-review 'src/**/features*.py'`

Read the target files fully before reviewing. Also read any related data loading, preprocessing, and evaluation files.

## Checklist

Work through `references/checklist.md`: data leakage, reproducibility, split hygiene, metric choice, eval-on-train bugs, and ML-specific code quality — each section marked must-fix or should-fix.

This reviews **code**. For the scientific/analytical validity of an analysis's conclusions (is the metric the right proxy, is the sample size adequate, does the conclusion follow from the numbers), use `/ds-tech-review` instead.

## Output format

### Summary
2-3 sentences on overall ML code quality and the most critical finding.

### Must Fix
Quote the exact code, file, and line. Explain the bug and the fix.

### Should Fix
Quality issues that do not immediately break correctness but reduce reliability or reproducibility.

### Nice to Have
Low-priority suggestions.

### Positive Observations
At least one genuine strength of the implementation.

---

Be specific: quote the exact line or block, name the file and line number. Reference the checklist item each finding corresponds to.

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 5 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
