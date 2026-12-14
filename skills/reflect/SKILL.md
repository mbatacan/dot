---
name: reflect
description: >-
  Review this session for corrections, misleading tool output, and repeated mistakes, and propose
  edits to existing skills, rules, or memory that would have prevented them. Proposes only; applies
  nothing without approval. Usage: /reflect
disable-model-invocation: true
---

Review this session and propose improvements to the setup.

Examples:
- `/reflect`

1. List the moments where the user corrected you, a tool or doc misled you, or the same mistake happened twice.
2. For each, say which existing file would have prevented it (a SKILL.md, `references/`, a `rules/*.md`, `CLAUDE.md`, or memory) and write the exact edit. Prefer a one-line change to an existing file over a new file.
3. If the project keeps a decision log (`docs/ml_spec.md` or a TSV per `skills/ds-flow/references/decision-log.md`), read its `reverted` and `inconclusive` rows and propose a one-line "do not retry X: why" note for the spec.
4. If a lesson repeats, check the "Rules and what enforces them" table in `CLAUDE.md`: a rule with no enforcer may deserve a test or hook; say so as a suggestion.
5. Drop lessons that only mattered to this conversation.

Present the proposed edits as a list and apply none. Wait for the user to approve each one.
