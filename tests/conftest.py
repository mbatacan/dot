import pytest


@pytest.fixture(autouse=True)
def no_hook_git_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Git hooks export GIT_DIR, which would send a test's `git init` into the real repo."""
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"):
        monkeypatch.delenv(name, raising=False)
