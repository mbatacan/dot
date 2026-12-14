#!/usr/bin/env bash
# Post-tool hook: TypeScript type checking (PostToolUse)
# Finds the project's local tsconfig.json and runs tsc --noEmit.
# Exit 2 = blocking (type errors must be fixed), Exit 0 = pass.

set -uo pipefail

INPUT=$(cat)
FILE=$(echo "$INPUT" | /usr/bin/jq -r '.tool_input.file_path // .tool_response.filePath // empty' 2>/dev/null)

# Fast exit for non-TypeScript or missing files
[[ -z "$FILE" ]] && exit 0
[[ "$FILE" =~ \.(ts|tsx)$ ]] || exit 0
[[ ! -f "$FILE" ]] && exit 0

# Walk up the directory tree to find tsconfig.json
find_tsconfig() {
  local dir="$1"
  while [[ "$dir" != "/" ]]; do
    if [[ -f "$dir/tsconfig.json" ]]; then
      echo "$dir"
      return 0
    fi
    dir="$(dirname "$dir")"
  done
  return 1
}

FILE_DIR="$(dirname "$FILE")"
PROJECT_ROOT=$(find_tsconfig "$FILE_DIR") || exit 0

# Use the project's local tsc if available, otherwise skip
TSC="$PROJECT_ROOT/node_modules/.bin/tsc"
if [[ ! -x "$TSC" ]]; then
  exit 0  # no local tsc installed in this project
fi

# Run type check from the project root
TSC_OUT=$(cd "$PROJECT_ROOT" && "$TSC" --noEmit 2>&1 || true)

if [[ -n "$TSC_OUT" ]]; then
  echo "[ts-check] TypeScript errors — fix before proceeding:"
  echo "$TSC_OUT"
  exit 2
fi

exit 0
