# Delegation

For handing work to a subagent or a background run.

1. Triage on criticality, reversibility, and verifiability. A few tool calls: do it yourself.
2. Split until each piece has a check you can run (`verifiable-units`). A piece with no check stays with you.
3. Write the brief: goal, inputs (paths, tables, run ids), scope (read-only unless it must write), deliverable, definition of done (`skills/capture/references/definition-of-done.md`), and the stop rule.
4. Pick the narrowest agent. Writers get disjoint file sets, and parallel writers get one worktree each (`isolation: "worktree"`); a single writer works in yours. For a smaller model, tell it to follow `fable-playbook.md`.
5. Name the human gates in the brief (`match-oversight-to-risk`). The agent stops at them.
6. On return, re-run one claimed number or finding yourself before relaying it. A claim with no evidence goes back.
7. Log the handoff and result in the decision log, with the `by` column.

Check: the brief alone tells a cold reader what done means and when to stop, and every relayed claim has evidence.
