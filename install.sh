#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="$SCRIPT_DIR/skills"

TARGET="agents"
MODE="copy"
SKILLS_FILTER=""
DRY_RUN=0
UNINSTALL=0

usage() {
  cat <<'EOF'
Install or uninstall iOS AppForge Skills across AI coding harnesses.

Usage:
  ./install.sh [options]

Options:
  --target <name>   Harness target: claude | codex | antigravity | cursor | agents | all
                    (default: agents -> ~/.agents/skills)
  --mode <mode>     Install mode: copy | symlink (default: copy)
  --skills <csv>    Comma-separated subset of skill names (default: all 27)
  --dry-run         Print planned operations without modifying the filesystem
  --uninstall       Remove only the managed skills from the target directory
  -h, --help        Show this help message

Examples:
  ./install.sh --target claude
  ./install.sh --target all --mode copy
  ./install.sh --target codex --skills ios-app-paywall-screen,mobile-ui-craft
  ./install.sh --target claude --uninstall
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --target)
      [ "$#" -ge 2 ] || { echo "Error: --target requires a value" >&2; exit 1; }
      TARGET="$2"
      shift 2
      ;;
    --mode)
      [ "$#" -ge 2 ] || { echo "Error: --mode requires a value" >&2; exit 1; }
      MODE="$2"
      shift 2
      ;;
    --skills)
      [ "$#" -ge 2 ] || { echo "Error: --skills requires a value" >&2; exit 1; }
      SKILLS_FILTER="$2"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --uninstall)
      UNINSTALL=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

case "$MODE" in
  copy|symlink) ;;
  *)
    echo "Error: invalid --mode '$MODE' (expected copy or symlink)" >&2
    exit 1
    ;;
esac

resolve_target_dirs() {
  case "$1" in
    claude)      printf '%s\n' "$HOME/.claude/skills" ;;
    codex)       printf '%s\n' "$HOME/.codex/skills" ;;
    antigravity) printf '%s\n' "$HOME/.gemini/antigravity/skills" ;;
    cursor)      printf '%s\n' "$HOME/.cursor/skills" ;;
    agents)      printf '%s\n' "$HOME/.agents/skills" ;;
    all)
      printf '%s\n' \
        "$HOME/.claude/skills" \
        "$HOME/.codex/skills" \
        "$HOME/.gemini/antigravity/skills" \
        "$HOME/.cursor/skills" \
        "$HOME/.agents/skills"
      ;;
    *)
      echo "Error: invalid --target '$1'" >&2
      exit 1
      ;;
  esac
}

# Build validated skill list
SELECTED_SKILLS=()
if [ -n "$SKILLS_FILTER" ]; then
  IFS=',' read -r -a RAW_SKILLS <<< "$SKILLS_FILTER"
  for s in "${RAW_SKILLS[@]}"; do
    s="$(printf '%s' "$s" | tr -d '[:space:]')"
    [ -n "$s" ] || continue
    if [ ! -d "$SKILLS_SRC/$s" ] || [ ! -f "$SKILLS_SRC/$s/SKILL.md" ]; then
      echo "Error: unknown skill '$s' (not found under $SKILLS_SRC)" >&2
      exit 1
    fi
    SELECTED_SKILLS+=("$s")
  done
else
  for d in "$SKILLS_SRC"/*/; do
    [ -f "${d}SKILL.md" ] || continue
    SELECTED_SKILLS+=("$(basename "$d")")
  done
fi

if [ "${#SELECTED_SKILLS[@]}" -eq 0 ]; then
  echo "Error: no skills selected" >&2
  exit 1
fi

# Resolve and deduplicate real destination directories (handles symlinked harness dirs)
RAW_TARGETS=()
while IFS= read -r line; do
  RAW_TARGETS+=("$line")
done < <(resolve_target_dirs "$TARGET")

UNIQUE_TARGETS=()
SEEN_REALPATHS=""
for t in "${RAW_TARGETS[@]}"; do
  if [ -d "$t" ]; then
    rp="$(cd "$t" 2>/dev/null && pwd -P)"
  else
    parent="$(dirname "$t")"
    if [ -d "$parent" ]; then
      rp="$(cd "$parent" 2>/dev/null && pwd -P)/$(basename "$t")"
    else
      rp="$t"
    fi
  fi
  if printf '%s\n' "$SEEN_REALPATHS" | grep -Fxq "$rp"; then
    echo "Skipping duplicate symlinked target: $t -> $rp"
    continue
  fi
  SEEN_REALPATHS="${SEEN_REALPATHS}${rp}"$'\n'
  UNIQUE_TARGETS+=("$t")
done

for dest_root in "${UNIQUE_TARGETS[@]}"; do
  if [ "$UNINSTALL" -eq 1 ]; then
    echo "Uninstalling ${#SELECTED_SKILLS[@]} skills from $dest_root"
    for s in "${SELECTED_SKILLS[@]}"; do
      dest="$dest_root/$s"
      if [ -e "$dest" ] || [ -L "$dest" ]; then
        if [ "$DRY_RUN" -eq 1 ]; then
          echo "  [dry-run] rm -rf $dest"
        else
          rm -rf "$dest"
        fi
      fi
    done
    continue
  fi

  echo "Installing ${#SELECTED_SKILLS[@]} skills to $dest_root (mode=$MODE)"
  if [ "$DRY_RUN" -eq 0 ]; then
    mkdir -p "$dest_root"
  else
    echo "  [dry-run] mkdir -p $dest_root"
  fi

  for s in "${SELECTED_SKILLS[@]}"; do
    src="$SKILLS_SRC/$s"
    dest="$dest_root/$s"
    if [ "$DRY_RUN" -eq 1 ]; then
      echo "  [dry-run] $MODE $src -> $dest"
      continue
    fi
    rm -rf "$dest"
    if [ "$MODE" = "symlink" ]; then
      ln -s "$src" "$dest"
    else
      cp -R "$src" "$dest"
      find "$dest" -name ".DS_Store" -delete 2>/dev/null || true
      find "$dest" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    fi
  done
done

echo "Done."
