# Long jobs

A step has two limits. The worker limit (default 45 minutes) covers the agent's own work. The job limit covers a training run or any command expected to take over 10 minutes. Stopping a worker does not stop what it started, so a long job is launched, watched, and stopped on its own.

## Worker: estimate, launch, leave

1. Run a tiny version first (a few rows, one epoch) and estimate the full run time.
2. If the brief gives no job limit, or the estimate is over it, do not launch. Report `BLOCKED` with the estimate, how you got it, and the limit you suggest (twice the estimate).
3. Write the command to `<job>.sh`, where `<job>` is the report path with `-job` in place of `.md`. It must print progress at least every few minutes and save checkpoints where the library can.
4. Launch it in its own process group, with these lines exactly. `nohup` fails inside the sandbox.

```bash
job=<job>
perl -e 'setpgrp; exec @ARGV' sh -c 'sh "$0.sh" > "$0.log" 2>&1; echo $? > "$0.exit"' "$job" </dev/null >"$job.err" 2>&1 &
echo $! > "$job.pid"
```

5. Check the log has started, then report `WAITING` with the estimate and end. Do not wait for the job.

## Orchestrator: wait

A `WAITING` report is not finished work. Run this with the shell tool's background option, its timeout above the limit:

```bash
job=<job> limit=<seconds>; pid=$(cat "$job.pid") || exit 1; SECONDS=0
while kill -0 "$pid" 2>/dev/null; do
  if [ "$SECONDS" -ge "$limit" ]; then
    if [ -n "$(find "$job.log" -mmin -10)" ]; then echo "over limit, still writing"; exit 0; fi
    kill -- "-$pid"; echo "stopped (job time)"; exit 0
  fi
  sleep 30
done
echo "job exit status: $(cat "$job.exit")"
```

- Exit status 0: resume the worker's session with its `--settings` to read the results and write the final report.
- Any other status, or no exit file: resume it with the status and the end of the log. It is a `FAILED` step.
- `over limit, still writing`: the job is still running. Show the user the last log lines and the time so far, and ask: how much longer, or stop. Run the wait again with their answer.
- `stopped (job time)`: a `BLOCKED` step. Say what checkpoint exists.

After a restart or a takeover, start the wait again for each job whose `.pid` is alive.

## Orchestrator: stop

Whenever you stop a step (time limit, `drop`, a user's stop), stop what it left running. First the job, after checking the process id is still this job:

```bash
pid=$(cat <job>.pid); ps -o command= -p "$pid" | grep -qF "<job>" && kill -- "-$pid"
```

Then anything else still working in the step's worktree. Never point this at the main checkout:

```bash
lsof -a -d cwd -Fpn 2>/dev/null | awk -v w="<step worktree>" '/^p/{p=substr($0,2)} /^n/{d=substr($0,2); if (d==w || index(d, w "/")==1) print p}'
```

Look at each with `ps -o pid,command -p <pids>`, then `kill` the ones the step started. Leave shells and editors the user opened there.

## Databricks runs

The run is on Databricks, so nothing above stops it. The worker writes the run ID and profile in its report; watch with `databricks jobs get-run <run-id>` and cancel with `databricks jobs cancel-run <run-id>`, both with `--profile`.
