"""PreToolUse hook: `git worktree add` must put the worktree in <repo>/.worktrees/.

Claude Code's own worktrees go in <repo>/.claude/worktrees/, which is also allowed.

Exit 2 blocks the call. A repo's worktrees then sit inside its project folder, where the app lists
them under the project and one set of folder permissions covers them.
"""

import json
import shlex
import subprocess
import sys
from pathlib import Path

OPTIONS_WITH_VALUE = {"-b", "-B", "--reason"}


def worktree_paths(command: str) -> list[tuple[str, str]]:
    """The `git -C` folder ("." without one) and path of each `git worktree add`."""
    lexer = shlex.shlex(command.replace("\n", ";"), posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    segments: list[list[str]] = [[]]
    for token in lexer:
        if set(token) <= set("();&|"):
            segments.append([])
        else:
            segments[-1].append(token)
    paths = []
    for words in segments:
        if "worktree" not in words or "add" not in words:
            continue
        repo = words[words.index("-C") + 1] if "-C" in words[: words.index("add")] else "."
        rest = iter(words[words.index("add") + 1 :])
        for word in rest:
            if word in OPTIONS_WITH_VALUE:
                next(rest, None)
            elif not word.startswith("-"):
                paths.append((repo, word))
                break
    return paths


def worktree_folders(cwd: Path) -> list[Path]:
    """The folders of the main checkout that may hold worktrees, whichever worktree `cwd` is in."""
    common = subprocess.run(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    root = Path(common).parent
    return [root / ".worktrees", root / ".claude" / "worktrees"]


def check(event: dict) -> str:
    """Return why this tool call is blocked, or "" to allow it."""
    if event.get("tool_name") != "Bash":
        return ""
    paths = worktree_paths(event.get("tool_input", {}).get("command", ""))
    if not paths:
        return ""
    cwd = Path(event.get("cwd") or ".")
    for repo, path in paths:
        base = cwd / Path(repo).expanduser()
        folders = [folder.resolve() for folder in worktree_folders(base)]
        target = (base / Path(path).expanduser()).resolve()
        if not any(target.is_relative_to(folder) for folder in folders):
            return f"put worktrees in {folders[0]}/<name>, not {target}"
    return ""


def main() -> None:
    """Read the hook event from stdin and block with a reason when the path is wrong."""
    reason = check(json.load(sys.stdin))
    if reason:
        print(f"[worktree-path] Blocked: {reason}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
