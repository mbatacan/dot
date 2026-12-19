import subprocess
from pathlib import Path

import pytest
from pre_tool_worktree_path import check, worktree_paths


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    return tmp_path


def event(repo: Path, command: str) -> dict:
    return {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(repo)}


def test_finds_the_path_after_options() -> None:
    assert worktree_paths("git worktree add -b feat ../x main") == [(".", "../x")]
    assert worktree_paths("cd a && git -C a worktree add --detach b") == [("a", "b")]
    assert worktree_paths("git status") == []


def test_git_c_is_judged_against_that_repo(repo: Path) -> None:
    here, other = repo / "here", repo / "other"
    for folder in (here, other):
        subprocess.run(["git", "init", "-q", str(folder)], check=True)
    assert check(event(here, f"git -C {other} worktree add {other}/.worktrees/x")) == ""
    assert check(event(here, f"git -C {other} worktree add .worktrees/x")) == ""
    assert str(other.resolve()) in check(event(here, f"git -C {other} worktree add ../x"))


def test_blocks_a_sibling_folder(repo: Path) -> None:
    assert "not" in check(event(repo, f"git worktree add ../{repo.name}-feat -b feat"))


def test_allows_the_general_worktrees_folder(repo: Path) -> None:
    assert check(event(repo, "git worktree add .worktrees/feat -b feat")) == ""


def test_allows_claude_codes_own_folder(repo: Path) -> None:
    assert check(event(repo, "git worktree add .claude/worktrees/feat -b feat")) == ""
    assert check(event(repo, f"git worktree add {repo}/.claude/worktrees/feat -b feat")) == ""
    assert check(event(repo, "git worktree add .claude/other/feat -b feat"))


def test_from_inside_a_worktree_the_main_folder_still_counts(repo: Path) -> None:
    subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t",
         "commit", "-q", "--allow-empty", "-m", "x"],
        check=True,
    )  # fmt: skip
    inside = repo / ".claude" / "worktrees" / "a"
    subprocess.run(
        ["git", "-C", str(repo), "worktree", "add", "-q", str(inside), "-b", "a"], check=True
    )
    ok = {
        "tool_name": "Bash",
        "tool_input": {"command": "git worktree add ../../b -b b"},
        "cwd": str(inside),
    }
    assert check(ok)  # ../../b is .claude/b: outside the folder


def test_ignores_other_tools_and_commands(repo: Path) -> None:
    assert check({"tool_name": "Read", "tool_input": {}, "cwd": str(repo)}) == ""
    assert check(event(repo, "git worktree list")) == ""
