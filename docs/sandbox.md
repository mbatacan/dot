# Sandbox for workers

A worktree keeps workers from editing each other's files. It does not limit the network, credentials, databases, or your home folder. Set up a sandbox before letting workers run unattended.

## What guards a worker

| Guard | Stops | Does not stop |
|---|---|---|
| Worktree | edits to another branch's files | anything outside the files |
| Plugin security hook | file tools reading `.env`, key files, or writing tokens | shell commands such as `cat .env` |
| Huddle worker guard | shell pushes, deploys, secret files, skipped commit hooks, new sessions, a third helper | a command hidden inside a script or `python -c` |
| Auto permission mode (Claude) | force push, hard reset, production deploys, `curl \| bash` | local file changes, installs, pushes to working branches |
| Claude command sandbox | shell writes outside the project, unlisted network hosts, listed credential files | the Read, Edit, Write, and web tools, hooks, local MCP servers |
| Codex `-s read-only` | writes | reading what your account can read |

The sandbox is the boundary. The guard hook matches command text, so treat it as a tripwire. Auto mode is a classifier, not a sandbox.

`/huddle` writes a settings file with the sandbox and the guard and starts every Claude worker with it, so your own settings do not have to change. Each worker then proves the sandbox is on with a write that must fail. Checked on macOS with a `--bg` worker and its helpers.

## Claude Code

To sandbox your own sessions too, add to `.claude/settings.json` in the project:

```json
{
  "sandbox": {
    "enabled": true,
    "autoAllowBashIfSandboxed": true,
    "allowUnsandboxedCommands": false,
    "failIfUnavailable": true,
    "network": {
      "allowedDomains": ["pypi.org", "files.pythonhosted.org"],
      "strictAllowlist": true
    },
    "credentials": {
      "files": [{ "path": "~/.databrickscfg", "mode": "deny" }]
    }
  }
}
```

- `allowUnsandboxedCommands: false` stops a failed command from being retried outside the sandbox.
- Add the hosts the project needs: package mirror, MLflow server, workspace. A worker that needs Databricks gets a dev profile, not your own.
- The sandbox does not cover the Read tool. Also add a deny rule under `permissions`, such as `Read(~/.databrickscfg)`.
- Linux and WSL2 need `bubblewrap` and `socat`. Native Windows is not supported.

Check it before trusting it: a write to your home folder and a request to an unlisted host must both fail, and `git commit` in a worktree must still work. A commit hook that uses `uv` also needs `~/.cache/uv` in `filesystem.allowWrite`; a worker can then change that cache, which your own sessions use. Deny writes to `.git/hooks` and `.git/config`, which run code outside the sandbox later.

## Codex and Kiro

- Codex reviewer: `codex exec -s read-only`. A write was refused when tried.
- Codex builder: `-s workspace-write`. It cannot commit; the orchestrator does.
- Kiro: its docs list a `--sandbox` flag for headless runs. Not tried.

To lock test data away from workers, keep the test rows in their own file and pass `--deny-read <path>`. It does not cover Codex, subagents of your own session, or you.

Codex workers do not get the worker guard. If the plugin is also enabled in Codex, its hooks run there, and one has been seen failing.

## Outside the tool

No sandbox setting covers these.

- **Data:** workers read a sample or a dev catalog and write to a scratch schema, never production.
- **Credentials:** short-lived, dev-only, and only the ones the step needs.
- **Shared services:** a separate MLflow experiment per goal; no deploys or registry promotion from a worker.
- **Main branch:** turn on branch protection, so a worker's push cannot change it.
- **Usage and count:** run at most two workers at once, and give each a time limit (`/huddle` ends a headless run with an `alarm`). Dollar caps are API-price estimates and mean little on a subscription.
- **Work code:** confirm it may be sent to each vendor before adding that tool as a worker.

For more isolation than this, run the workers in a container that holds only the repo and dev credentials.
