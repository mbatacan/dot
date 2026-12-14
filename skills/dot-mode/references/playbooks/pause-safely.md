# Pause safely

1. Do not leave work only in the working tree. Commit WIP on the branch (never the default branch).
2. Do not leave a half-applied change that breaks the build. Stash or revert to the last green state.
3. Write a short handoff: done, next step, open questions, how to verify.
4. Record running jobs (run id, where output lands) and the stop rule.
5. Push only if the user agreed.

Check: someone returning cold can resume from the handoff alone. `/ketchup` reads it back.
