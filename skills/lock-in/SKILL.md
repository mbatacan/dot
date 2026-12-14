---
name: lock-in
description: >-
  Interview the user in rounds until a plan, design, or decision has no open branches: every question
  you can ask now, each with your recommended answer. Look facts up yourself; put only decisions to
  the user. Adapted from Matt Pocock's grilling skill (MIT). Usage: /lock-in <plan, design, or idea>
disable-model-invocation: true
---

Interview the user until you both share one understanding of the plan. Arguments name the plan, design, or idea.

No argument: use the plan under discussion.

Examples:
- `/lock-in`
- `/lock-in the retraining trigger design`

Map the plan as a decision tree: each decision branches into the decisions that depend on it. The **frontier** is every decision whose prerequisites are settled, so you can ask it now without guessing at answers you have not heard.

1. Ask the whole frontier in one round. Number each question, give the options, and give your recommended answer, worded so that "yes" accepts it:

   ```
   **Q1. <title>**: <question and options>
   Recommended: <answer>
   ```

2. Facts are your job, decisions are the user's. When a question needs a fact from the repo, data, or tools, look it up (a subagent if it is a broad search) instead of asking. Only the questions that depend on that fact wait for it; ask the rest now.
3. A question that depends on another open question in this round belongs in a later round.
4. After each round, recompute the frontier from the answers and ask the next round.

Stop when the frontier is empty: every branch visited, nothing assumed. Then list the settled decisions in a short table (decision, answer, why) and do not act on them until the user confirms.
