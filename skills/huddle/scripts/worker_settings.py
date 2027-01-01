"""Write the settings file every huddle worker is launched with: sandbox plus guard hook."""

import argparse
import json
import shlex
import sys
from pathlib import Path

WORKER_PLUGIN = "ds-lifecycle@dot"
SECRET_FILES = ["~/.databrickscfg", "~/.netrc", "~/.ssh", "~/.aws"]


def worker_plugins(extra: list[str]) -> dict[str, bool]:
    """Turn off every plugin the user has on, except ds-lifecycle and the ones a step needs."""
    user = json.loads((Path.home() / ".claude" / "settings.json").read_text())
    keep = {WORKER_PLUGIN, *extra}
    return {name: name in keep for name in {*user.get("enabledPlugins", {}), *keep}}


def build_settings(
    repo: Path, state_dir: Path, domains: list[str], deny_read: list[Path], plugins: list[str]
) -> dict:
    """Sandbox that must start, plus a PreToolUse guard for shell, file reads, and helpers."""
    guard = Path(__file__).with_name("worker_guard.py")
    guard_dir = state_dir / "guard"
    command = shlex.join(["python3", str(guard), str(guard_dir)])
    denied = SECRET_FILES + [str(p) for p in deny_read]
    folders = {"~/.ssh", "~/.aws"} | {str(p) for p in deny_read if p.is_dir()}
    # A permission rule reads "/x" as relative to the project; "//x" is the filesystem root.
    rules = [
        ("/" + p if p.startswith("/") else p) + ("/**" if p in folders else "") for p in denied
    ]
    return {
        "enabledPlugins": worker_plugins(plugins),
        "attribution": {"commit": "", "pr": ""},
        "worktree": {"baseRef": "head"},
        "env": {"MLFLOW_DISABLE_TELEMETRY": "true"},
        "sandbox": {
            "enabled": True,
            "autoAllowBashIfSandboxed": True,
            "allowUnsandboxedCommands": False,
            "failIfUnavailable": True,
            "network": {"allowedDomains": domains, "strictAllowlist": True},
            "filesystem": {
                "allowWrite": [str(state_dir), "~/.cache/uv"],
                "denyWrite": [
                    str(repo / ".git" / "hooks"),
                    str(repo / ".git" / "config"),
                    str(guard_dir),
                ],
            },
            "credentials": {"files": [{"path": p, "mode": "deny"} for p in denied]},
        },
        "permissions": {"deny": [f"Read({rule})" for rule in rules]},
        "hooks": {
            "PreToolUse": [
                {
                    "matcher": "Bash|Read|Write|Edit|MultiEdit|Agent|Task",
                    "hooks": [{"type": "command", "command": command}],
                }
            ]
        },
    }


def main(argv: list[str] | None = None) -> None:
    """Write <state-dir>/guard/worker-settings.json and print its path."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True, help="main checkout")
    parser.add_argument("--state-dir", type=Path, required=True, help="plan and report folder")
    parser.add_argument("--allow-domain", action="append", default=[], help="repeatable")
    parser.add_argument(
        "--deny-read", type=Path, action="append", default=[], help="test data; repeatable"
    )
    parser.add_argument(
        "--plugin", action="append", default=[], help="extra plugin to load; repeatable"
    )
    args = parser.parse_args(argv)
    repo, state = args.repo.resolve(), args.state_dir.expanduser().resolve()
    if not (repo / ".git").is_dir():
        sys.exit(f"error: {repo} is not a main checkout (no .git directory)")
    deny_read = [p.expanduser().resolve() for p in args.deny_read]
    missing = [str(p) for p in deny_read if not p.exists()]
    if missing:
        sys.exit(f"error: --deny-read path does not exist: {', '.join(missing)}")
    (state / "guard").mkdir(parents=True, exist_ok=True)
    out = state / "guard" / "worker-settings.json"
    out.write_text(
        json.dumps(build_settings(repo, state, args.allow_domain, deny_read, args.plugin), indent=2)
        + "\n"
    )
    print(out)


if __name__ == "__main__":
    main()
