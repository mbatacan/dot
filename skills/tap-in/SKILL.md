---
name: tap-in
description: >-
  Turn questions the user cannot answer alone into a questionnaire for one expert (a system owner,
  engineer, or stakeholder) to fill in async or in a meeting. Adapted from Matt Pocock's
  to-questionnaire skill (MIT). Usage: /tap-in <decision or topic> [for=<who>]
disable-model-invocation: true
---

Write a questionnaire that pulls out what an expert knows and the user does not. Arguments name the decision or topic; `for=<who>` names the recipient.

No argument: use the open questions in the conversation, and ask who the questionnaire is for.

Examples:
- `/tap-in`
- `/tap-in how refunds are booked for=finance lead`

1. Collect the open questions from the conversation (a `/lock-in` round, a `/learn` session, a plan). Drop any you can answer from the repo, data, or documents; answer those yourself and cite the source.
2. Keep only questions the recipient is the right person to answer. Order them so earlier answers do not change later questions; put anything that depends on an earlier answer under it as a follow-up.
3. For each question give one or two lines of context (why it matters, what it changes), and the options you see if there are any. Leave space for the answer and for "who else would know".
4. Use the recipient's vocabulary, not the codebase's. Define any term they might not share.
5. Save it as Markdown where the repo keeps such notes (`docs/` if none), named `questionnaire-<topic>.md`, and say where. Do not send it anywhere.

Format:

```markdown
# <Topic>: questions for <recipient>

Why: <one sentence on the decision this feeds>

## 1. <Question>
Context: <why it matters>
Options: <if any>
Answer:
Who else would know:
```

When the answers come back, read them in, update the plan or learning workspace, and list what is still open.
