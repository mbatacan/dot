"""Read a repo's Python structure (files, imports, classes, entry points) into one JSON graph."""

import argparse
import ast
import json
import subprocess
import sys
from pathlib import Path


def tracked_files(repo: Path) -> list[str]:
    """Files git tracks in `repo`; raises if it is not a git repo."""
    out = subprocess.run(
        ["git", "ls-files"], cwd=repo, capture_output=True, text=True, check=True
    ).stdout
    return sorted(out.splitlines())


def module_names(path: str) -> list[str]:
    """Dotted names a tracked .py file can be imported as (with and without a src/ prefix)."""
    parts = path[:-3].split("/")
    if parts[-1] == "__init__":
        parts = parts[:-1]
    names = [".".join(parts)]
    if parts and parts[0] == "src":
        names.append(".".join(parts[1:]))
    return [n for n in names if n]


def imported_names(tree: ast.Module, package: list[str]) -> list[str]:
    """Every dotted name the module imports, with relative imports made absolute."""
    names: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names += [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                keep = package[: len(package) - node.level + 1]
                base = ".".join([*keep, base] if base else keep)
            names += [f"{base}.{a.name}" for a in node.names] + [base]
    return names


def is_main_guard(node: ast.stmt) -> bool:
    """True for `if __name__ == "__main__":`."""
    return (
        isinstance(node, ast.If)
        and isinstance(node.test, ast.Compare)
        and isinstance(node.test.left, ast.Name)
        and node.test.left.id == "__name__"
    )


def build_graph(repo: Path) -> dict:
    """Parse every tracked .py file into one graph.

    Args:
        repo: root of a git repo.

    Returns:
        `files` (all tracked paths), `modules` (per .py file: the repo files it imports, its
        classes with bases and public methods, its public functions, whether it is an entry
        point), `most_imported` (files ranked by how many others import them), and `unparsable`.
    """
    files = tracked_files(repo)
    py = [f for f in files if f.endswith(".py")]
    index = {name: f for f in py for name in module_names(f)}
    modules: dict[str, dict] = {}
    unparsable: list[str] = []
    for f in py:
        try:
            tree = ast.parse((repo / f).read_text(errors="replace"))
        except SyntaxError:
            unparsable.append(f)
            continue
        package = module_names(f)[-1].split(".")
        if not f.endswith("__init__.py"):
            package = package[:-1]
        imports: set[str] = set()
        for name in imported_names(tree, package):
            while name and name not in index:
                name = name.rpartition(".")[0]
            if name and index[name] != f:
                imports.add(index[name])
        modules[f] = {
            "imports": sorted(imports),
            "classes": [
                {
                    "name": n.name,
                    "line": n.lineno,
                    "bases": [ast.unparse(b) for b in n.bases],
                    "methods": [
                        m.name
                        for m in n.body
                        if isinstance(m, ast.FunctionDef | ast.AsyncFunctionDef)
                        and not m.name.startswith("_")
                    ],
                }
                for n in tree.body
                if isinstance(n, ast.ClassDef)
            ],
            "functions": [
                {"name": n.name, "line": n.lineno}
                for n in tree.body
                if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef)
                and not n.name.startswith("_")
            ],
            "entry_point": any(is_main_guard(n) for n in tree.body),
        }
    counts: dict[str, int] = {}
    for m in modules.values():
        for target in m["imports"]:
            counts[target] = counts.get(target, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return {
        "files": files,
        "modules": modules,
        "most_imported": [{"path": p, "imported_by": n} for p, n in ranked[:15]],
        "unparsable": unparsable,
    }


def changed_modules(old: dict, new: dict) -> list[str]:
    """Paths added, removed, or whose structure differs between two graphs."""
    a, b = old.get("modules", {}), new.get("modules", {})
    return sorted(p for p in a.keys() | b.keys() if a.get(p) != b.get(p))


def main() -> None:
    """Write the graph, or with --check list the modules that changed since it was written."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path("."))
    parser.add_argument("--out", type=Path, default=Path("docs/map_out.graph.json"))
    parser.add_argument("--check", action="store_true", help="compare with --out; write nothing")
    args = parser.parse_args()
    graph = build_graph(args.repo)
    if args.check:
        changed = changed_modules(json.loads(args.out.read_text()), graph)
        print("\n".join(changed) if changed else "up to date")
        sys.exit(1 if changed else 0)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(graph, indent=1) + "\n")
    print(
        f"Wrote {args.out}: {len(graph['modules'])} modules, "
        f"{sum(len(m['classes']) for m in graph['modules'].values())} classes, "
        f"{sum(m['entry_point'] for m in graph['modules'].values())} entry points"
    )


if __name__ == "__main__":
    main()
