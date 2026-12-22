---
name: review
description: Perform a thorough code quality review of files, staged changes, or the last commit
---

Perform a thorough code quality review of: $ARGUMENTS

No argument: review the files written or modified in this session.

Examples:
- `/review`
- `/review staged`
- `/review last commit`
- `/review src/churn/etl/load.py`

- If $ARGUMENTS is `staged` → review all currently staged git changes (`git diff --cached`)
- If $ARGUMENTS is `last commit` → review the most recent commit (`git diff HEAD~1 HEAD`)
- Otherwise treat $ARGUMENTS as a file path or glob

## Checklist

Work through `references/checklist.md`: security, general code quality, documentation, testing, and language-specific sections (Python, ML/DS/DE, TypeScript) — apply only the sections relevant to the files under review.

This is a general code-quality review. For ML-specific concerns (leakage, reproducibility, split hygiene, metric choice), use `/ml-review` instead or in addition. For the scientific/analytical validity of an analysis (not its code), use `/ds-tech-review`.

## Output format

Produce a structured review with these exact sections:

### Summary
2-3 sentences on overall quality and any patterns worth noting.

### Request
What the request or spec asked for that is missing, and what was added that nobody asked for. With no request or spec at hand, say so.

### Must Fix
Blocking issues: security vulnerabilities, correctness bugs, crashes, type safety holes.
Quote the exact code and explain the fix.

### Should Fix
Quality issues: missing tests, missing docs, missing type hints, unclear variable names.
Quote the exact code and suggest the improvement.

### Nice to Have
Minor style or structural improvements that are low priority.

### Positive Observations
What was done well — always include at least one concrete example.

Be specific in every finding: quote the exact line or block, name the file and line number, and explain what to change and why.
