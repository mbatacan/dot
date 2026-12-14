#!/usr/bin/env bash
# Post-tool hook: Ruff format + lint for Python files (PostToolUse)
# Exit 2 = blocking (syntax error), Exit 1 = non-blocking warning, Exit 0 = pass

set -uo pipefail

INPUT=$(cat)
FILE=$(echo "$INPUT" | /usr/bin/jq -r '.tool_input.file_path // .tool_response.filePath // empty' 2>/dev/null)

# Fast exit for non-Python or missing files
[[ -z "$FILE" ]] && exit 0
[[ "$FILE" != *.py ]] && exit 0
[[ "$FILE" =~ (__pycache__|\.venv|/venv/|\.tox) ]] && exit 0
[[ ! -f "$FILE" ]] && exit 0

UVX="$(command -v uvx || true)"

if [[ -z "$UVX" ]]; then
  echo "[python-format] uvx not found on PATH — install uv. Skipping format/lint."
  exit 1
fi
RUFF=("$UVX" ruff)

# Format first (blocking on failure — means syntax error in the file)
if ! "${RUFF[@]}" format --quiet "$FILE" 2>&1; then
  echo "[python-format] ruff format failed on $FILE — possible syntax error. Fix before proceeding."
  exit 2
fi

# Lint with auto-fix (non-blocking — warn about remaining issues)
RUFF_OUT=$("${RUFF[@]}" check --fix --quiet "$FILE" 2>&1 || true)
WARN=0
if [[ -n "$RUFF_OUT" ]]; then
  echo "[python-format] ruff findings in $FILE (auto-fixed where possible):"
  echo "$RUFF_OUT"
  WARN=1
fi

# Type-check with ty (non-blocking — ty is still evolving, don't fall back to
# a different type checker on failure, just report and move on). ty prints
# "All checks passed!" to stdout even on success, so check its exit code —
# not whether output is non-empty.
TY_OUT=$("$UVX" ty check "$FILE" 2>&1)
TY_STATUS=$?
if [[ "$TY_STATUS" -ne 0 ]]; then
  echo "[python-format] ty findings in $FILE:"
  echo "$TY_OUT"
  WARN=1
fi

exit "$WARN"
