# Fix root causes

Reproduce first, then ask why until you reach the cause.

- A failing test or command that shows the wrong output comes before the fix.
- Do not patch the symptom (a clip, a fillna, a retry) without knowing why.
- Rerun the reproduction after the fix.

Playbook: `bug-fix.md`.
