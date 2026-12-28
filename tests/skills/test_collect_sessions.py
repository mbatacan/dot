import json
from datetime import UTC, datetime
from pathlib import Path

from collect_sessions import clean, collect, drop_notes, project_name, render, take_notes

SINCE = datetime(2026, 1, 1, tzinfo=UTC)


def _claude(kind: str, text: str, minute: int = 0, **extra: object) -> dict:
    return {
        "type": kind,
        "timestamp": f"2026-01-02T00:{minute:02}:00Z",
        "cwd": "/home/me/git/shop",
        "message": {"content": text},
        **extra,
    }


def _codex(kind: str, text: str, minute: int) -> dict:
    item = {"type": kind, "content": [{"type": "text", "text": text}]}
    when = f"2026-01-03T00:{minute:02}:00Z"
    return {"timestamp": when, "payload": {"type": "item_completed", "item": item}}


def _meta(source: object) -> dict:
    payload = {"cwd": "/home/me/git/shop", "source": source}
    return {"type": "session_meta", "timestamp": "2026-01-03T00:00:00Z", "payload": payload}


def _write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row) for row in rows))


HUMAN = {"origin": {"kind": "human"}}


def test_keeps_typed_messages_and_skips_injected_ones(tmp_path: Path) -> None:
    rows = [
        _claude("assistant", "I used pip."),
        _claude("user", "no, use uv", 1, **HUMAN),
        _claude("user", "<task-notification>done</task-notification>", 2),
        _claude("user", "a helper's brief", 3, isSidechain=True, **HUMAN),
        _claude("user", "<system-reminder>be nice</system-reminder>", 4, **HUMAN),
    ]
    _write(tmp_path / ".claude/projects/shop/a.jsonl", rows)
    entries = collect(tmp_path, SINCE)
    assert [(e.kind, e.text) for e in entries] == [("reply", "I used pip."), ("user", "no, use uv")]
    assert entries[1].source.endswith("a.jsonl:2")


def test_skips_headless_claude_sessions(tmp_path: Path) -> None:
    rows = [_claude("user", "worker brief"), _claude("assistant", "done", 1)]
    _write(tmp_path / ".claude/projects/shop/a.jsonl", rows)
    assert collect(tmp_path, SINCE) == []


def test_skips_codex_exec_reviews_and_imported_chats(tmp_path: Path) -> None:
    folder = tmp_path / ".codex/sessions/2026"
    typed = _codex("UserMessage", "typed in codex", 5)
    _write(folder / "exec.jsonl", [_meta("exec"), typed])
    _write(folder / "review.jsonl", [_meta({"subagent": "guardian"}), typed])
    imported = [
        _codex("UserMessage", "copied from claude", 0),
        _codex("AgentMessage", "[external_agent_tool_call: Bash]", 0),
    ]
    _write(folder / "chat.jsonl", [_meta("vscode"), *imported, typed])
    assert [e.text for e in collect(tmp_path, SINCE)] == ["typed in codex"]


def test_skips_a_later_import_into_an_open_codex_chat(tmp_path: Path) -> None:
    rows = [
        _meta("vscode"),
        _codex("UserMessage", "typed before", 5),
        _codex("UserMessage", "copied later", 30),
        _codex("AgentMessage", "[external_agent_tool_call: Bash]", 30),
    ]
    _write(tmp_path / ".codex/sessions/2026/chat.jsonl", rows)
    assert [e.text for e in collect(tmp_path, SINCE)] == ["typed before"]


def test_a_background_session_counts_only_when_the_user_came_back_to_it(tmp_path: Path) -> None:
    rows = [_claude("user", f"message {i}", i, sessionKind="bg", **HUMAN) for i in range(2)]
    path = tmp_path / ".claude/projects/shop/a.jsonl"
    _write(path, rows[:1])
    assert collect(tmp_path, SINCE) == []
    _write(path, rows)
    assert len(collect(tmp_path, SINCE)) == 2


def test_skips_the_summary_that_continues_a_compacted_session(tmp_path: Path) -> None:
    rows = [_claude("user", "This session is being continued from a previous one.", 0, **HUMAN)]
    _write(tmp_path / ".claude/projects/shop/a.jsonl", rows)
    assert collect(tmp_path, SINCE) == []


def test_old_messages_and_long_repeats_are_dropped(tmp_path: Path) -> None:
    long = "please always run the tests first"
    rows = [
        {**_claude("user", "too old", 0, **HUMAN), "timestamp": "2025-12-01T00:00:00Z"},
        *[_claude("user", text, i, **HUMAN) for i, text in enumerate([long, long, "yes", "yes"])],
    ]
    _write(tmp_path / ".claude/projects/shop/a.jsonl", rows)
    assert [e.text for e in collect(tmp_path, SINCE)] == [long, "yes", "yes"]


def test_secrets_are_redacted() -> None:
    samples = [
        "ghp_" + "a1" * 18,
        "password=hunter2hunter2",
        "Authorization: Bearer " + "x" * 30,
        "postgres://admin:s3cr3tpw@db/prod",
    ]
    for sample in samples:
        assert "[redacted]" in clean(f"use {sample} here", 500), sample


def test_digest_pairs_a_correction_with_the_reply_and_groups_errors(tmp_path: Path) -> None:
    error = [{"type": "tool_result", "is_error": True, "content": "no such table"}]
    rows = [
        _claude("assistant", "I used pip."),
        _claude("user", "no, use uv", 1, **HUMAN),
        *[{**_claude("user", "", m), "message": {"content": error}} for m in (2, 3)],
    ]
    _write(tmp_path / ".claude/projects/shop/a.jsonl", rows)
    digest = render("shop", collect(tmp_path, SINCE))
    assert "- agent, line 1: I used pip.\n- **user**, line 2: no, use uv" in digest
    assert "- 2 times, last at" in digest


def test_worktrees_count_under_their_repo() -> None:
    assert project_name("/home/me/git/shop/.claude/worktrees/fix") == "shop"
    assert project_name("/home/me/git/shop/.worktrees/fix") == "shop"


def test_a_subfolder_counts_under_its_repo(tmp_path: Path) -> None:
    (tmp_path / "shop/.git").mkdir(parents=True)
    assert project_name(str(tmp_path / "shop/src/app")) == "shop"


def test_notes_are_read_once_and_later_ones_wait_for_the_next_run(tmp_path: Path) -> None:
    inbox, run_dir = tmp_path / "inbox.md", tmp_path / "run"
    run_dir.mkdir()
    assert take_notes(tmp_path, run_dir) == 0
    drop_notes(tmp_path, run_dir)
    inbox.write_text("first\npassword=hunter2hunter2\n")
    assert take_notes(tmp_path, run_dir) == 2
    assert (run_dir / "notes.md").read_text() == "first\n[redacted]\n"
    with inbox.open("a") as file:
        file.write("written during the run\n")
    drop_notes(tmp_path, run_dir)
    assert inbox.read_text() == "written during the run\n"


def test_keeps_a_message_sent_while_the_agent_was_working(tmp_path: Path) -> None:
    queued = {"type": "queued_command", "prompt": "also add a test", **HUMAN}
    rows = [
        _claude("user", "fix the bug", 0, **HUMAN),
        _claude("attachment", "", 1, attachment=queued),
    ]
    _write(tmp_path / ".claude/projects/shop/a.jsonl", rows)
    assert [e.text for e in collect(tmp_path, SINCE)] == ["fix the bug", "also add a test"]
