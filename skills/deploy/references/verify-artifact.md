# Verify the artifact

"The job succeeded" is a proxy. Check the real thing before calling a data or model deployment done. Each check is a small script or query whose output you keep.

## A table written by a pipeline

- Row count is what the source implies, and the grain holds (no duplicate keys on the declared key).
- A re-run changes nothing (idempotent), so run it twice and compare counts and a checksum.
- Required columns are non-null at the expected rate, and the schema matches the contract.
- The partition or time range written is the one the run was meant to write.

## A model

- It loads by its registered name and alias (`models:/<catalog>.<schema>.<model>@<alias>`), not by a run path on someone's machine.
- It scores a fixed sample through the serving code, and the predictions for the known rows match the values from training time. A mismatch is train/serve skew.
- Input with a missing value, an unseen category, and an out-of-range number returns a defined result or a clear error, not a silent wrong answer.

## An endpoint or job

- The endpoint answers real-shaped input with non-error responses, and the latency is in range.
- Failures are counted. A fast response can be a rejection.
- Rollback was exercised once: repoint the alias and confirm the previous version serves.

Say what you did not check.
