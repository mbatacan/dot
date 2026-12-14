import json
import subprocess
import sys
from pathlib import Path

from repo_graph import build_graph, changed_modules

SCRIPT = Path(__file__).resolve().parents[2] / "skills/map-out/scripts/repo_graph.py"
FILES = {
    "src/pkg/__init__.py": "",
    "src/pkg/data.py": "def load() -> list:\n    return []\n\n\ndef _hidden() -> None:\n    pass\n",
    "src/pkg/model.py": (
        "from .data import load\n\n\n"
        "class Base:\n    pass\n\n\n"
        "class Model(Base):\n    def fit(self) -> None:\n        load()\n\n"
        "    def _check(self) -> None:\n        pass\n"
    ),
    "scripts/train.py": (
        'from pkg.model import Model\n\nif __name__ == "__main__":\n    Model().fit()\n'
    ),
    "bad.py": "def broken(:\n",
    "README.md": "hi\n",
}


def make_repo(tmp_path: Path) -> Path:
    """A tiny git repo with a src-layout package, a script, and a file that does not parse."""
    for path, text in FILES.items():
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_text(text)
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
    return tmp_path


def test_graph_holds_imports_classes_entry_points_and_ranking(tmp_path: Path) -> None:
    graph = build_graph(make_repo(tmp_path))
    modules = graph["modules"]
    assert modules["src/pkg/model.py"]["imports"] == ["src/pkg/data.py"]
    assert modules["scripts/train.py"]["imports"] == ["src/pkg/model.py"]
    model = modules["src/pkg/model.py"]["classes"][1]
    assert (model["name"], model["bases"], model["methods"]) == ("Model", ["Base"], ["fit"])
    assert [f["name"] for f in modules["src/pkg/data.py"]["functions"]] == ["load"]
    assert [p for p, m in modules.items() if m["entry_point"]] == ["scripts/train.py"]
    assert graph["unparsable"] == ["bad.py"]
    assert "README.md" in graph["files"]
    assert {r["path"] for r in graph["most_imported"]} == {"src/pkg/data.py", "src/pkg/model.py"}


def test_check_reports_modules_whose_structure_changed(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    run = [sys.executable, str(SCRIPT), "--repo", str(repo), "--out", str(repo / "g.json")]
    subprocess.run(run, check=True, capture_output=True)
    assert subprocess.run([*run, "--check"], capture_output=True, text=True).returncode == 0

    (repo / "src/pkg/data.py").write_text("def load_all() -> list:\n    return []\n")
    result = subprocess.run([*run, "--check"], capture_output=True, text=True)
    assert result.returncode == 1 and result.stdout.split() == ["src/pkg/data.py"]
    assert changed_modules(json.loads((repo / "g.json").read_text()), build_graph(repo)) == [
        "src/pkg/data.py"
    ]
