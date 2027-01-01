import json
from pathlib import Path

import pytest
from worker_guard import blocked_command, check
from worker_settings import main


@pytest.fixture(autouse=True)
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A home folder whose settings turn on two plugins besides ds-lifecycle."""
    plugins = {"ds-lifecycle@dot": True, "databricks@x": True, "playwright@x": True}
    (tmp_path / "home" / ".claude").mkdir(parents=True)
    settings = tmp_path / "home" / ".claude" / "settings.json"
    settings.write_text(json.dumps({"enabledPlugins": plugins}))
    monkeypatch.setenv("HOME", str(tmp_path / "home"))


@pytest.mark.parametrize(
    "command",
    [
        "git push",
        "git -C ../wt push origin x",
        "cd x && git push -q",
        "FOO=1 git push",
        "cat .env",
        "head -1 ~/.databrickscfg",
        "kubectl apply -f k8s/",
        "databricks bundle deploy -t prod",
        "claude --bg 'x'",
        "echo ok\ncodex exec 'x'",
        "gh pr merge 1",
        "git commit --no-verify -m x",
        "git commit -anm x",
        "git -C ../wt commit -n -m x",
        "git -c core.hooksPath=/dev/null commit -m x",
        "ls # list files\ngit push",
        "echo a#b; git push",
        "cat > n.md <<'E'\nit's\nE\ngit push",
        'echo "a <<E"\ngit push\nE',
        "ls # <<E\ngit push\nE",
    ],
)
def test_blocks(command: str) -> None:
    assert blocked_command(command)


@pytest.mark.parametrize(
    "command",
    [
        "git commit -m 'push the fix'",
        "git commit -am 'add -n flag'",
        "git log -n 3",
        "git status",
        "uv run pytest -q",
        "cat .env.example.md",
        "grep -rn claude docs",
        "kubectl get pods",
        "cat > n.md <<'E'\nit's done\nE",
    ],
)
def test_allows(command: str) -> None:
    assert not blocked_command(command)


def test_two_helpers_and_no_helpers_of_helpers(tmp_path: Path) -> None:
    event = {"tool_name": "Agent", "session_id": "w1", "tool_input": {"model": "haiku"}}
    assert not check(event, tmp_path)
    assert not check(event, tmp_path)
    assert "2 helpers" in check(event, tmp_path)
    assert "helpers may not" in check({**event, "session_id": "w2", "agent_id": "a"}, tmp_path)


@pytest.mark.parametrize(
    "tool_input", [{}, {"model": "opus"}, {"model": "haiku", "subagent_type": "fork"}]
)
def test_helpers_must_name_a_cheap_model(tmp_path: Path, tool_input: dict) -> None:
    event = {"tool_name": "Agent", "session_id": "w1", "tool_input": tool_input}
    assert "model" in check(event, tmp_path)


def test_settings_force_the_sandbox_and_protect_git_hooks(tmp_path: Path) -> None:
    repo, state = tmp_path / "repo", tmp_path / "state"
    (repo / ".git").mkdir(parents=True)
    main(["--repo", str(repo), "--state-dir", str(state), "--allow-domain", "pypi.org"])
    settings = json.loads((state / "guard" / "worker-settings.json").read_text())
    sandbox = settings["sandbox"]
    assert "advisorModel" not in settings
    assert settings["attribution"]["commit"] == "" and settings["worktree"]["baseRef"] == "head"
    assert sandbox["enabled"] and sandbox["failIfUnavailable"]
    assert not sandbox["allowUnsandboxedCommands"]
    assert sandbox["network"]["allowedDomains"] == ["pypi.org"]
    assert str(repo.resolve() / ".git" / "hooks") in sandbox["filesystem"]["denyWrite"]
    assert str(state.resolve() / "guard") in sandbox["filesystem"]["denyWrite"]
    with pytest.raises(SystemExit):
        main(["--repo", str(tmp_path), "--state-dir", str(state)])


def test_workers_load_only_the_plugins_they_need(tmp_path: Path) -> None:
    repo, state = tmp_path / "repo", tmp_path / "state"
    (repo / ".git").mkdir(parents=True)
    main(["--repo", str(repo), "--state-dir", str(state), "--plugin", "databricks@x"])
    settings = json.loads((state / "guard" / "worker-settings.json").read_text())
    assert settings["enabledPlugins"] == {
        "ds-lifecycle@dot": True,
        "databricks@x": True,
        "playwright@x": False,
    }


def test_workers_cannot_edit_the_guard(tmp_path: Path) -> None:
    def write(path: Path) -> str:
        return check(
            {"tool_name": "Write", "tool_input": {"file_path": str(path)}}, tmp_path / "guard"
        )

    assert write(tmp_path / "guard" / "worker-settings.json")
    assert not write(tmp_path / "report.md")


def test_denied_data_cannot_be_read(tmp_path: Path) -> None:
    repo, state, held_out = tmp_path / "repo", tmp_path / "state", tmp_path / "test_months.csv"
    (repo / ".git").mkdir(parents=True)
    args = ["--repo", str(repo), "--state-dir", str(state), "--deny-read", str(held_out)]
    with pytest.raises(SystemExit):
        main(args)
    held_out.write_text("x")
    main(args)
    settings = json.loads((state / "guard" / "worker-settings.json").read_text())
    denied = [f["path"] for f in settings["sandbox"]["credentials"]["files"]]
    assert str(held_out.resolve()) in denied
    assert f"Read(/{held_out.resolve()})" in settings["permissions"]["deny"]
