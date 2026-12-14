---
name: wait-for-reset
description: >-
  Pause without ending the session until a rate-limit/usage-limit resets — Claude Code's own usage
  window, an API's 429 Retry-After, or a training/data job's stated ETA. Usage: /wait-for-reset
  [reason] [duration-or-until]
---

Wait out: $ARGUMENTS

No argument: find the signal in recent tool output (Step 1). If there is none, ask until when.

Examples:
- `/wait-for-reset`
- `/wait-for-reset 45m`
- `/wait-for-reset training job 2026-11-14T18:30:00`

This is for "something is blocked until a known time, and stopping the session would lose the thread" — not a generic sleep. Use it when you have an actual reset/retry signal, not a vague guess.

## Step 1: Find the signal

Look for, in order of preference:
1. **An explicit argument** — a duration (`45m`, `1h30m`) or an ISO timestamp, if the user gave one.
2. **An HTTP 429 response** in recent tool output — a `Retry-After` header (delta-seconds or HTTP-date) or an `X-RateLimit-Reset` header (usually a unix timestamp).
3. **A Claude Code usage-limit message** — if a recent system reminder or tool error states a reset time, use that.
4. **A stated job ETA** — e.g. a training script's log line ("~45 min remaining") or a known scheduled completion time.

If none of these are present, **don't guess a wait time** — ask the user what to wait for and how long, or how they'd like to proceed. A silent made-up duration is worse than asking.

## Step 2: Compute the wait

```bash
uv run --project "${CLAUDE_PLUGIN_ROOT}" python "${CLAUDE_PLUGIN_ROOT}/skills/wait-for-reset/scripts/compute_wait.py" --duration <45m> | --retry-after <value> | --until <iso-timestamp>
```

This prints the number of seconds to wait, with a 15s buffer added by default (resets and ETAs are estimates — waking up a few seconds early just means hitting the limit again immediately).

## Step 3: Wait without ending the session

Use the `Monitor` tool — not a foreground blocking `Bash` sleep, and not `ScheduleWakeup` (that's specific to `/loop` dynamic mode; use it instead of Monitor only if you're actually running inside a `/loop`).

```
Monitor({
  command: "sleep <seconds>; echo 'wait complete: <reason>'",
  description: "<what you're waiting for and why>",
  timeout_ms: min(<seconds> * 1000 + 5000, 1800000)
})
```

**Monitor caps out at 30 minutes (1,800,000 ms) per arm.** If the computed wait exceeds that:
- Arm it for 1800 seconds at a time.
- On each expiry notification, recompute remaining time (don't just count arms — re-check the actual signal if it's cheap to, e.g. re-request the rate-limited endpoint's headers) and re-arm if time remains.
- Tell the user once, up front, what's being waited for and roughly when it'll resume — don't repeat this on every re-arm, that's noise.

While waiting, if there's independent work that doesn't depend on the blocked resource, keep making progress on it instead of sitting idle — the point of Monitor over a blocking sleep is exactly that you're not stuck.

## Step 4: Resume

When the wait completes, retry the original blocked action (the API call, the training status check, etc.) once. If it's still rate-limited or not ready, treat that as a new signal and go back to Step 1 rather than assuming the first estimate was simply wrong.

## Step 5: Report

What was waited for, how long, and the outcome of the retried action. If you had to re-arm more than once, say so — a much-longer-than-expected wait is itself worth surfacing, not silently absorbing.
