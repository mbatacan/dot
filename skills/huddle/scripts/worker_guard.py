"""PreToolUse hook for huddle workers. Exit 2 blocks the call; any error blocks too."""

import json
import re
import shlex
import sys
from pathlib import Path

MAX_HELPERS = 2
HELPER_MODELS = ("haiku", "sonnet")
SECRET_PATH = re.compile(
    r"(^|/)\.env(\.\w+)?$|\.databrickscfg$|\.netrc$|\.aws/credentials$|/id_(rsa|ed25519|ecdsa)$"
)
# (program, subcommands). An empty tuple blocks the program outright.
BLOCKED_COMMANDS = [
    ("git", ("push",)),
    ("gh", ("pr", "repo", "release")),
    ("databricks", ("bundle",)),
    ("kubectl", ("apply", "delete")),
    ("terraform", ("apply", "destroy")),
    ("claude", ()),
    ("codex", ()),
]
GIT_OPTIONS_WITH_VALUE = {"-C", "-c"}
# Quoted text (kept), a comment (dropped), or a heredoc (only its opening line kept).
NOT_COMMANDS = re.compile(
    r"""('[^']*'|"(?:\\.|[^"\\])*"|\\.)|(?<!\S)#[^\n]*"""
    r"""|((?<!<)<<-?[ \t]*(['"]?)(\w+)\3(?=[\s;&|)<>])[^\n]*)\n(?:.*?\n)??[ \t]*\4(?=\n|\Z)""",
    re.DOTALL,
)
SKIPS_HOOKS = re.compile(r"^(--no-verify|-[aqsv]*n[a-zA-Z]*)$")


def blocked_command(command: str) -> str:
    """Return why a shell command is not allowed, or "" if it is."""
    command = NOT_COMMANDS.sub(lambda m: m[1] or m[2] or "", command)
    lexer = shlex.shlex(command.replace("\n", ";"), posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    segments: list[list[str]] = [[]]
    for token in lexer:
        if set(token) <= set("();&|"):
            segments.append([])
        else:
            segments[-1].append(token)
    for words in segments:
        while words and re.match(r"^\w+=", words[0]):
            words = words[1:]
        if not words:
            continue
        secret = next((w for w in words if SECRET_PATH.search(w)), None)
        if secret:
            return f"reads or writes a secret file: {secret}"
        program, rest = Path(words[0]).name, words[1:]
        if program == "git" and any("core.hookspath" in w.lower() for w in rest):
            return "workers may not turn off git hooks"
        while program == "git" and len(rest) > 1 and rest[0] in GIT_OPTIONS_WITH_VALUE:
            rest = rest[2:]
        if program == "git" and rest[:1] == ["commit"] and any(map(SKIPS_HOOKS.match, rest)):
            return "workers may not skip the commit hook"
        for name, subcommands in BLOCKED_COMMANDS:
            if program == name and (not subcommands or (rest and rest[0] in subcommands)):
                return f"workers may not run `{' '.join([name, *rest[:1]])}`"
    return ""


def check(event: dict, guard_dir: Path) -> str:
    """Return why this tool call is blocked, or "" to allow it."""
    tool, tool_input = event.get("tool_name", ""), event.get("tool_input", {})
    if tool == "Bash":
        return blocked_command(tool_input.get("command", ""))
    if tool == "Read":
        path = tool_input.get("file_path", "")
        return f"secret file: {path}" if SECRET_PATH.search(path) else ""
    if tool in ("Write", "Edit", "MultiEdit"):
        path = Path(tool_input.get("file_path", "")).resolve()
        if path.is_relative_to(guard_dir.resolve()):
            return f"workers may not change the guard: {path}"
    if tool in ("Agent", "Task"):
        if event.get("agent_id"):
            return "helpers may not start helpers"
        if (
            tool_input.get("subagent_type") == "fork"
            or tool_input.get("model") not in HELPER_MODELS
        ):
            return "set the helper's model: haiku to read, sonnet to write (no forks)"
        counter = guard_dir / f"helpers-{event['session_id']}"
        used = int(counter.read_text()) if counter.exists() else 0
        if used >= MAX_HELPERS:
            return f"a worker gets {MAX_HELPERS} helpers, and both are used"
        counter.write_text(str(used + 1))
    return ""


def main() -> None:
    """Read the hook event from stdin and block with a reason when a rule says so."""
    try:
        reason = check(json.load(sys.stdin), Path(sys.argv[1]))
    except Exception as error:  # a guard that errors must block, never wave the call through
        reason = f"guard failed: {error!r}"
    if reason:
        print(f"[worker-guard] Blocked: {reason}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
