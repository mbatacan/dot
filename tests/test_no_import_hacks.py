import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Scripts must run standalone with no repo-relative imports; tests get paths from pyproject.
FORBIDDEN = re.compile(r"sys\.path\.(insert|append)|os\.chdir|from shared|import shared")


def test_no_sys_path_edits_chdir_or_shared_imports():
    offenders = []
    for folder in ("skills", "scripts", "tests", "hooks", "plugins"):
        for path in (ROOT / folder).rglob("*.py"):
            if path == Path(__file__):
                continue
            for n, line in enumerate(path.read_text().splitlines(), 1):
                if FORBIDDEN.search(line):
                    offenders.append(f"{path.relative_to(ROOT)}:{n}: {line.strip()}")
    assert not offenders, "import hacks found:\n" + "\n".join(offenders)
