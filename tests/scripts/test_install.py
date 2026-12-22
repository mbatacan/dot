import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _run(home: Path, stubs: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run install.sh against a temp HOME with a stub `uv` that runs the export with this Python."""
    uv = stubs / "uv"
    uv.write_text(
        '#!/bin/bash\n[ "$1" = run ] || exit 0\n'
        f'while [ "$1" != python ]; do shift; done; shift; exec {sys.executable} "$@"\n'
    )
    uv.chmod(0o755)
    env = {
        "HOME": str(home),
        "PATH": f"{stubs}:/usr/bin:/bin",
        "CLAUDE_HOME": str(home / ".claude"),
        "CODEX_HOME": str(home / ".codex"),
        "OPENCODE_HOME": str(home / ".config/opencode"),
        "DOT_BUILD_DIR": str(home / "build"),  # never touch the real repo build/
        "DOT_GIT_HOOKS_DIR": str(home / "git-hooks"),  # nor the real .git/hooks
        "DOT_ALLOW_WORKTREE": "1",  # safe here: every target is under the temp HOME
    }
    return subprocess.run(
        ["bash", str(ROOT / "install.sh"), *args],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )


def test_install_refuses_real_home_from_worktree(tmp_path: Path) -> None:
    """A linked worktree is temporary, so nothing in HOME may link into it."""
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "install.sh").write_text((ROOT / "install.sh").read_text())
    (repo / ".git").write_text("gitdir: elsewhere\n")
    result = subprocess.run(
        ["bash", str(repo / "install.sh")],
        env={"HOME": str(tmp_path / "home"), "PATH": "/usr/bin:/bin"},
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1 and "git worktree" in result.stderr
    assert not (tmp_path / "home").exists()


def test_install_links_backs_up_and_restores(tmp_path: Path) -> None:
    """Existing files are backed up, replaced by links into the repo, and put back by --restore."""
    home, stubs = tmp_path / "home", tmp_path / "stubs"
    stubs.mkdir()
    (home / ".codex").mkdir(parents=True)
    (home / ".codex" / "AGENTS.md").write_text("work instructions")
    (home / ".vimrc").write_text("work vimrc")

    _run(home, stubs)
    agents = home / ".codex" / "AGENTS.md"
    assert (
        agents.is_symlink() and (home / "build") in agents.resolve().parents
    )  # generated, in the temp build dir
    assert (home / ".vimrc").resolve() == ROOT / "vim" / ".vimrc"
    assert (home / "git-hooks" / "post-merge").resolve().name == "refresh-install"
    assert (home / "git-hooks" / "pre-commit").resolve() == ROOT / "scripts/git-hooks/pre-commit"
    ds_mode = home / ".agents" / "skills" / "ds-mode"  # Codex and OpenCode read skills from here
    assert (ds_mode / "references" / "playbooks" / "ds-project.md").is_file()
    assert (ds_mode / "references" / "guide-template.md").is_file()
    assert not list((home / ".codex").glob("*.bak*"))
    backups = list((home / ".dot-backups").glob("*" + str(agents)))
    assert backups and backups[0].read_text() == "work instructions"

    _run(home, stubs)  # idempotent: no second backup of our own links
    assert len(list((home / ".dot-backups").glob("*" + str(agents)))) == 1

    _run(home, stubs, "--restore")
    assert agents.read_text() == "work instructions" and not agents.is_symlink()
    assert (home / ".vimrc").read_text() == "work vimrc"


def test_install_reports_a_link_to_a_removed_skill(tmp_path: Path) -> None:
    """A dead link into this repo is named but left alone; a dead link elsewhere is ignored."""
    home, stubs = tmp_path / "home", tmp_path / "stubs"
    stubs.mkdir()
    (home / ".codex").mkdir(parents=True)
    skills = home / ".agents" / "skills"
    skills.mkdir(parents=True)
    (skills / "gone").symlink_to(ROOT / "skills" / "gone")
    (skills / "other").symlink_to(tmp_path / "elsewhere")

    stderr = _run(home, stubs).stderr
    assert f"stale    {skills / 'gone'}" in stderr and "other" not in stderr
    assert (skills / "gone").is_symlink()
