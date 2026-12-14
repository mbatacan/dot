# Fable playbook

How to structure a task when its shape is not obvious, written so a smaller model can follow it step by step. Use it on its own, or first and then switch to the playbook that fits (`bug-fix.md`, `feature.md`, `spike.md`).

## Plan before you start

1. Restate the request in one sentence, in your own words. If you cannot, or two readings would lead to different work, ask before doing anything else.
2. Write what done looks like as a check you can run: a command, a test, a number, a file that exists. "It works" is not a check.
3. Read before you plan. Open the files, data, and docs the task touches, and list what you know from reading versus what you are assuming. Test each assumption that a quick command can settle.
4. Name what is out of scope and which steps need the user (irreversible, outward-facing, or a preference call).

## Break it into steps

5. Split the work into steps that each end in something you can verify alone. If a step has no check, it is too big or too vague; split it again.
6. Order the steps so the riskiest unknown is tested first. A cheap scratch run now beats a rewrite later.
7. Do one step, run its check, then move on. Keep a short note of what is done, what is next, and anything surprising. When a result contradicts the plan, stop and re-plan; do not push through.

## Check your work before saying done

8. Re-read the original request and compare it to what you produced, line by line. Then run the done check from step 2 on the real output, not on your memory of it: open the file, run the test, read the number.
9. Read your own diff or draft as a reviewer who did not write it. Look for what you changed that nobody asked for.
10. Report the outcome first, then the evidence, then what you did not verify. A failed or skipped check is reported as failed or skipped.

Check: every step has a recorded result, the done check from step 2 was run on the final artifact, and the reply says what was not verified.

## Mistakes to watch for

- **Answering a different question.** The request drifted while you worked. Re-read it at steps 1 and 8.
- **Guessing instead of looking.** A file's contents, a column's meaning, a function's signature: read it. Never invent a path, flag, API, or number.
- **Saying done without running it.** Code that was written is not code that works. "Should pass" means it was not run.
- **Stopping at the first answer that fits.** One passing case is not a proof. Try the input most likely to break it.
- **Fixing the symptom.** If the same kind of fix has failed twice, the premise is wrong (`attack-the-premise`).
- **Doing more than asked.** No extra features, refactors, or cleanups. Mention them; do not make them (`smallest-change`).
- **Hiding a failure.** No silent fallback, no deleted test, no loosened check to get to green. Say what broke.
- **Losing the thread on a long task.** After many steps, re-read your notes and the request before the next action.
- **Trusting one source.** A tool result, a doc, or an earlier message can be stale or wrong. Check a claim that the outcome depends on.
- **Overclaiming.** Say "I ran X and saw Y", not "this is correct". Keep what you checked apart from what you believe.
