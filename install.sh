#!/usr/bin/env bash
# Bootstrap a new workstation from this repo. Idempotent: safe to re-run.
# Everything is a symlink into this repo. Whatever was there before is moved to
# ~/.dot-backups/<stamp>/ (never deleted); `./install.sh --restore` undoes the links.
# Missing prerequisites are errors.
set -euo pipefail

DOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_HOME="${CLAUDE_HOME:-$HOME/.claude}"
STAMP="$(date +%Y%m%d%H%M%S)"
BACKUP_ROOT="${DOT_BACKUP_DIR:-$HOME/.dot-backups}"
MANIFEST="$BACKUP_ROOT/manifest"
BUILD_DIR="${DOT_BUILD_DIR:-$DOT_DIR/build}"
GIT_HOOKS_DIR="${DOT_GIT_HOOKS_DIR:-$DOT_DIR/.git/hooks}"
SUMMARY=()

note() { SUMMARY+=("$1"); }

# restore: remove every link this script made and put the latest backup of each target back.
restore() {
  [ -f "$MANIFEST" ] || { echo "nothing to restore: no $MANIFEST" >&2; exit 1; }
  while IFS= read -r dst; do
    if [ -L "$dst" ] && [[ "$(readlink "$dst")" == "$DOT_DIR"/* || "$(readlink "$dst")" == "$BUILD_DIR"/* ]]; then
      rm "$dst"
      echo "unlinked $dst"
    fi
    local latest=""
    for dir in "$BACKUP_ROOT"/*/; do
      [ -e "${dir%/}$dst" ] || [ -L "${dir%/}$dst" ] && latest="${dir%/}$dst"
    done
    if [ -n "$latest" ] && [ ! -e "$dst" ] && [ ! -L "$dst" ]; then
      mv "$latest" "$dst"
      echo "restored $dst <- $latest"
    fi
  done < "$MANIFEST"
}
if [ "${1:-}" = "--restore" ]; then
  restore
  exit 0
fi

# A linked worktree (.git is a file) is temporary; home links into it would break when it is removed.
if [ -f "$DOT_DIR/.git" ] && [ -z "${DOT_ALLOW_WORKTREE:-}" ]; then
  echo "error: $DOT_DIR is a git worktree. Run install.sh from the main checkout." >&2
  exit 1
fi

# link <source> <target>: symlink target -> source, backing up whatever is already there.
link() {
  local src="$1" dst="$2"
  mkdir -p "$(dirname "$dst")"
  if [ -L "$dst" ] && [ "$(readlink "$dst")" = "$src" ]; then
    note "ok       $dst (already linked)"
    return
  fi
  if [ -e "$dst" ] || [ -L "$dst" ]; then
    mkdir -p "$(dirname "$BACKUP_ROOT/$STAMP$dst")"
    mv "$dst" "$BACKUP_ROOT/$STAMP$dst"
    note "backup   $dst -> $BACKUP_ROOT/$STAMP$dst"
  fi
  ln -s "$src" "$dst"
  mkdir -p "$BACKUP_ROOT"
  grep -qxF "$dst" "$MANIFEST" 2>/dev/null || echo "$dst" >> "$MANIFEST"
  note "linked   $dst -> $src"
}

# 1. Dotfiles and Claude global config
link "$DOT_DIR/claude/CLAUDE.md" "$CLAUDE_HOME/CLAUDE.md"
link "$DOT_DIR/rules" "$CLAUDE_HOME/rules"
link "$DOT_DIR/vim/.vimrc" "$HOME/.vimrc"
# Re-run this script after pull or branch switch so generated exports never go stale.
for hook in post-merge post-checkout; do
  link "$DOT_DIR/scripts/git-hooks/refresh-install" "$GIT_HOOKS_DIR/$hook"
done
# Checks before every commit, using local tools only (no hook repos to fetch).
link "$DOT_DIR/scripts/git-hooks/pre-commit" "$GIT_HOOKS_DIR/pre-commit"
for tool in uv gitleaks; do
  command -v "$tool" >/dev/null 2>&1 || note "manual   '$tool' not found; the pre-commit hook needs it (see README, Pre-commit checks)"
done

# 2. settings.json is copied, not linked: Claude Code rewrites it and parts are machine-specific.
if [ -e "$CLAUDE_HOME/settings.json" ]; then
  if diff -q "$DOT_DIR/claude/settings.json" "$CLAUDE_HOME/settings.json" >/dev/null; then
    note "ok       $CLAUDE_HOME/settings.json (matches repo)"
  else
    note "skipped  $CLAUDE_HOME/settings.json exists and differs from claude/settings.json (review: diff claude/settings.json $CLAUDE_HOME/settings.json)"
  fi
else
  mkdir -p "$CLAUDE_HOME"
  cp "$DOT_DIR/claude/settings.json" "$CLAUDE_HOME/settings.json"
  note "copied   $CLAUDE_HOME/settings.json"
fi

# 3. Tooling: uv is a hard prerequisite; ruff and ty install through it.
if ! command -v uv >/dev/null 2>&1; then
  echo "error: uv is not installed. Install it first: https://docs.astral.sh/uv/getting-started/installation/" >&2
  exit 1
fi
uv tool install ruff >/dev/null && note "ok       ruff (uv tool)"
uv tool install ty >/dev/null && note "ok       ty (uv tool)"

# 4. Codex / OpenCode (whichever is present): shared skills, flattened instructions, agents.
#    Skills are linked one by one into ~/.agents/skills (read by both tools) because that
#    directory may hold other skills. Instructions and agents are generated into build/
#    (gitignored) and each file is symlinked into the harness home.
#    Only the core skills/ and agents/ are exported. Extra plugins under plugins/ are
#    opt-in: DOT_PLUGINS="<name>" ./install.sh (space-separated), so opt-in skills and
#    agents never land in a shared work setup by default.
#    DOT_PROFILE=work adds claude/work.md (parallel subagent use) to the generated AGENTS.md;
#    DOT_WORK_MODEL / DOT_WORK_EFFORT optionally pin the Codex agents' model and reasoning effort.
DOT_PLUGINS="${DOT_PLUGINS:-}"
DOT_PROFILE="${DOT_PROFILE:-}"
CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
OPENCODE_HOME="${OPENCODE_HOME:-$HOME/.config/opencode}"
EXPORT_ARGS=(--dot-dir "$DOT_DIR" --stamp "$STAMP")
GENERATED=()  # "<build dir>:<harness home>" pairs to link after export
if [ -d "$CODEX_HOME" ] || command -v codex >/dev/null 2>&1; then
  EXPORT_ARGS+=(--codex-home "$BUILD_DIR/codex")
  GENERATED+=("$BUILD_DIR/codex:$CODEX_HOME")
fi
if [ -d "$OPENCODE_HOME" ] || command -v opencode >/dev/null 2>&1; then
  EXPORT_ARGS+=(--opencode-home "$BUILD_DIR/opencode")
  GENERATED+=("$BUILD_DIR/opencode:$OPENCODE_HOME")
fi
if [ "${#EXPORT_ARGS[@]}" -gt 4 ]; then
  skill_dirs=("$DOT_DIR"/skills/*/)
  for plugin in $DOT_PLUGINS; do
    [ -d "$DOT_DIR/plugins/$plugin" ] || { echo "error: DOT_PLUGINS names unknown plugin '$plugin'" >&2; exit 1; }
    skill_dirs+=("$DOT_DIR/plugins/$plugin"/skills/*/)
    EXPORT_ARGS+=(--plugin "$plugin")
  done
  for skill_dir in "${skill_dirs[@]}"; do
    link "${skill_dir%/}" "$HOME/.agents/skills/$(basename "$skill_dir")"
  done
  for skill_link in "$HOME/.agents/skills"/*; do
    if [ -L "$skill_link" ] && [ ! -e "$skill_link" ] && [[ "$(readlink "$skill_link")" == "$DOT_DIR"/* ]]; then
      echo "stale    $skill_link: its skill is gone. Remove it with: rm $skill_link" >&2
    fi
  done
  if [ -n "$DOT_PROFILE" ]; then
    EXPORT_ARGS+=(--profile "$DOT_PROFILE")
    [ -z "${DOT_WORK_MODEL:-}" ] || EXPORT_ARGS+=(--model "$DOT_WORK_MODEL")
    [ -z "${DOT_WORK_EFFORT:-}" ] || EXPORT_ARGS+=(--reasoning-effort "$DOT_WORK_EFFORT")
  fi
  rm -rf "$BUILD_DIR/codex" "$BUILD_DIR/opencode"
  EXPORT_OUT="$(uv run --no-project --python 3.11 python "$DOT_DIR/scripts/export_harnesses.py" "${EXPORT_ARGS[@]}")"
  while IFS= read -r line; do note "$line"; done <<< "$EXPORT_OUT"
  for pair in "${GENERATED[@]}"; do
    while IFS= read -r built; do
      link "$built" "${pair#*:}${built#"${pair%%:*}"}"
    done < <(find "${pair%%:*}" -type f | sort)
  done
else
  note "skipped  Codex/OpenCode not found (no ~/.codex, ~/.config/opencode, or CLI on PATH)"
fi

# 5. Plugin: register this repo as a local marketplace and install ds-lifecycle.
if command -v claude >/dev/null 2>&1; then
  claude plugin marketplace add "$DOT_DIR"
  claude plugin install ds-lifecycle@dot
  note "ok       ds-lifecycle plugin (marketplace: $DOT_DIR)"
  note "note     web, TypeScript, and design rules load only with matching files; to load one from the start, add @~/.claude/rules/<name>.md to that repo's CLAUDE.md"
else
  note "manual   claude CLI not found. Later run: claude plugin marketplace add $DOT_DIR && claude plugin install ds-lifecycle@dot"
fi

echo
printf '%s\n' "${SUMMARY[@]}"
