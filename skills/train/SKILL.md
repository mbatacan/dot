---
name: train
description: >-
  Run a training entry point, capture metrics from stdout/logs, and emit a concise run summary.
  Usage: /train <script-or-config> [args...]
---

Run training for: $ARGUMENTS

No argument: use the repo's training entry point (`scripts/train*.py`, a train job in `databricks.yml`, or the command in `docs/ml_spec.md`) with its default config. If there are several, ask which.

Examples:
- `/train`
- `/train scripts/train.py`
- `/train configs/xgb.yaml`

## Step 1: Identify the entry point

- Ends in `.py` → run as `uv run python <script> [remaining args]`
- Ends in `.yaml`/`.yml` → look for a trainer script that accepts `--config`; common pattern: `uv run python train.py --config <file>`
- Bare name (no extension) → check `scripts/train_<name>.py`, `src/<name>/train.py`, or a `Makefile` target

Fall back to `python -m <module>` if `uv` isn't available in the target project.

## Step 2: Pre-flight checks

- Verify the entry point file exists.
- If deps look missing, run `uv sync` first.
- Check that data paths referenced in the config/script exist; warn if not.
- Check that a random seed is set in the script or config.

## Step 3: Run training

```bash
uv run python <script> [args] 2>&1 | tee /tmp/train_run.log
```

If there's no output for >2 minutes, note that training may still be running rather than assuming it's stuck.

## Step 4: Parse metrics

```bash
uv run --project "${CLAUDE_PLUGIN_ROOT}" python "${CLAUDE_PLUGIN_ROOT}/skills/train/scripts/parse_metrics.py" /tmp/train_run.log
```

This extracts key=value metrics, counts JSON metric lines, finds MLflow/W&B run URLs, and lists recent artifact-file mentions from the captured log.

## Step 5: Check for artifacts

Look for new `.pt`, `.pkl`, `.h5`, `.ckpt`, `.joblib`, `.bin` files in `models/`, `checkpoints/`, `artifacts/`, or the current directory (cross-check against what `parse_metrics.py` found in the log). Report path and size; warn if >100 MB that it shouldn't be committed to git.

## Step 6: Report

```
## Training Run: <script>

**Status**: completed / failed (exit code <N>)

### Metrics
[from parse_metrics.py output]

### Artifacts
- Path: <path> — Size: <MB>

### Tracking
- MLflow / W&B run URLs (from parse_metrics.py), or "not detected"

### Issues
- [Any flags from pre-flight or training output]

### Suggested next steps
1. ...
```

## Next step

End the reply with one line, `Next: <exact invocation>`, taken from stage 4 of `skills/ds-flow/references/stages.md`, or the loop-back there if its trigger fired. Name a gate (test set, deploy, promote) as the user's call.
