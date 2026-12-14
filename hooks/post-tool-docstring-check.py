#!/usr/bin/env python3
"""
Post-tool hook: Missing docstring warning for Python files (PostToolUse).
Warns (non-blocking) when public functions/classes lack docstrings.
Exit 1 = non-blocking warning, Exit 0 = pass.
"""

import ast
import json
import os
import sys


def has_docstring(node: ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef) -> bool:
    """Check if an AST node has a docstring as its first body statement."""
    return (
        bool(node.body)
        and isinstance(node.body[0], ast.Expr)
        and isinstance(node.body[0].value, ast.Constant)
        and isinstance(node.body[0].value.value, str)
    )


def check_missing_docstrings(file_path: str) -> list[str]:
    """Return a list of violation strings for public items missing docstrings."""
    try:
        with open(file_path, encoding="utf-8") as f:
            source = f.read()
    except OSError:
        return []

    try:
        tree = ast.parse(source, filename=file_path)
    except SyntaxError:
        return []  # syntax errors are handled by the ruff hook

    violations = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.name.startswith("_"):
                continue  # skip private members
            if not has_docstring(node):
                kind = "class" if isinstance(node, ast.ClassDef) else "function"
                violations.append(f"  Line {node.lineno}: {kind} `{node.name}` missing docstring")
    return violations


def main() -> None:
    raw = sys.stdin.read()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        sys.exit(0)

    file_path = (
        (data.get("tool_input") or {}).get("file_path")
        or (data.get("tool_response") or {}).get("filePath")
        or ""
    )

    if not file_path.endswith(".py"):
        sys.exit(0)

    basename = os.path.basename(file_path)
    # Skip test files and generated/migration files
    if (
        basename.startswith("test_")
        or basename.endswith("_test.py")
        or "migrations" in file_path
        or "__pycache__" in file_path
        or "conftest" in basename
    ):
        sys.exit(0)

    violations = check_missing_docstrings(file_path)
    if violations:
        print(f"[docstring-check] {file_path}: public items missing docstrings:")
        print("\n".join(violations))
        sys.exit(1)  # non-blocking warning

    sys.exit(0)


if __name__ == "__main__":
    main()
