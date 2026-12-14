#!/usr/bin/env python3
"""Check that this machine's Claude Code, Codex and OpenCode setups point at this repo.

Read-only. Exits non-zero if any check fails. Run: uv run python scripts/check_harnesses.py
"""

import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

DOT = Path(__file__).resolve().parents[1]
HOME = Path.home()
PLUGINS = os.environ.get("DOT_PLUGINS", "").split()  # same opt-in as install.sh
failures: list[str] = []


def expected_skill_dirs() -> list[Path]:
    """Core skills plus those of any plugin named in DOT_PLUGINS."""
    return [
        *DOT.glob("skills/*/"),
        *(d for p in PLUGINS for d in DOT.glob(f"plugins/{p}/skills/*/")),
    ]


def check(name: str, ok: bool, detail: str = "") -> None:
    """Print one PASS/FAIL line and record failures."""
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail and not ok else ""))
    if not ok:
        failures.append(name)


def check_claude() -> None:
    """Global instructions and the local marketplace point into this repo."""
    check(
        "claude: CLAUDE.md links to repo",
        (HOME / ".claude/CLAUDE.md").resolve() == DOT / "claude/CLAUDE.md",
    )
    check("claude: rules/ links to repo", (HOME / ".claude/rules").resolve() == DOT / "rules")
    markets = json.loads((HOME / ".claude/plugins/known_marketplaces.json").read_text())
    check(
        "claude: marketplace 'dot' path is this repo",
        markets.get("dot", {}).get("source", {}).get("path") == str(DOT),
        str(markets.get("dot")),
    )


def check_shared_skills() -> None:
    """Every skill is linked into ~/.agents/skills (read by Codex and OpenCode) and resolves."""
    skill_dirs = expected_skill_dirs()
    bad = [
        d.name for d in skill_dirs if (HOME / ".agents/skills" / d.name).resolve() != d.resolve()
    ]
    check("shared: ~/.agents/skills links resolve to repo", not bad, f"bad: {bad}")


def check_generated_exports() -> None:
    """Installed Codex/OpenCode agent files and AGENTS.md equal a fresh export of the repo."""
    with tempfile.TemporaryDirectory() as tmp:
        codex, opencode = Path(tmp) / "codex", Path(tmp) / "opencode"
        subprocess.run(
            [sys.executable, str(DOT / "scripts/export_harnesses.py"), "--dot-dir", str(DOT)]
            + ["--codex-home", str(codex), "--opencode-home", str(opencode)]
            + [arg for p in PLUGINS for arg in ("--plugin", p)],
            check=True,
            capture_output=True,
        )
        for label, fresh, installed in (
            ("codex", codex, HOME / ".codex"),
            ("opencode", opencode, HOME / ".config/opencode"),
        ):
            stale = []
            for p in (f for f in fresh.rglob("*") if f.is_file()):
                live = installed / p.relative_to(fresh)
                if not live.is_file() or live.read_text() != p.read_text():
                    stale.append(str(p.relative_to(fresh)))
            check(f"{label}: installed exports match repo", not stale, f"stale: {stale[:3]}")


def check_opencode_skills() -> None:
    """OpenCode's most recent session was given every skill in this repo.

    OpenCode records the skill list it injects into each session's prompt in its SQLite
    database, so this reads what OpenCode actually loaded instead of asking a model.
    Run `opencode` once after changing skills to refresh it.
    """
    db_path = HOME / ".local/share/opencode/opencode.db"
    if not db_path.is_file():
        check("opencode: skills visible to OpenCode", False, f"no database at {db_path}")
        return
    expected = {d.name for d in expected_skill_dirs()}
    with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as db:
        sessions = db.execute(
            "select i.current_values, i.initial_values from instruction_state i"
            " left join session_v2 s on s.id = i.session_id order by s.time_updated desc"
        ).fetchall()
        for current_values, initial_values in sessions:
            state = {**json.loads(initial_values), **json.loads(current_values)}
            blob_hash = state.get("core/skill-guidance")
            if blob_hash:
                row = db.execute(
                    "select value from instruction_blob where hash = ?", (blob_hash,)
                ).fetchone()
                loaded = {entry["id"] for entry in json.loads(row[0])}
                missing = sorted(expected - loaded)
                check("opencode: skills visible to OpenCode", not missing, f"missing: {missing}")
                return
    check("opencode: skills visible to OpenCode", False, "no session has a skill list yet")


if __name__ == "__main__":
    check_claude()
    check_shared_skills()
    check_generated_exports()
    check_opencode_skills()
    sys.exit(1 if failures else 0)
