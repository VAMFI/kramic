#!/usr/bin/env bash
# Kramic Cross-Harness Installer (v0.1.0)
# Copyright (c) 2026 VAMFI Inc. — MIT License
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$SCRIPT_DIR"
SKILL_SRC="$REPO_ROOT/skills/kramic"
VALIDATOR="$REPO_ROOT/scripts/validate_kramic.py"

HARNESSES="all"
DRY_RUN=0
UNINSTALL=0
FORCE=0

usage() {
  cat <<'EOF'
Usage: install.sh [OPTIONS]

Install or uninstall the Kramic skill (skills/kramic) across supported harnesses.

Options:
  --harness <list>   Comma-separated targets or "all" (default: all)
                     Targets: antigravity, codex, gemini, claude, cursor, agents
  --dry-run          Print planned actions without writing or deleting files
  --uninstall        Remove installed kramic skill from selected harnesses
  --force            Install even if target parent harness directory does not exist yet
  -h, --help         Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --harness)
      [[ $# -ge 2 ]] || { echo "Error: --harness requires a value" >&2; exit 2; }
      HARNESSES="$2"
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
    --force)
      FORCE=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

target_for_harness() {
  case "$1" in
    antigravity) printf '%s/.gemini/config/skills/kramic\n' "$HOME" ;;
    codex)       printf '%s/.codex/skills/kramic\n' "$HOME" ;;
    gemini)      printf '%s/.gemini/skills/kramic\n' "$HOME" ;;
    claude)      printf '%s/.claude/skills/kramic\n' "$HOME" ;;
    cursor)      printf '%s/.cursor/skills/kramic\n' "$HOME" ;;
    agents)      printf '%s/.agents/skills/kramic\n' "$HOME" ;;
    *)
      echo "Error: unknown harness '$1' (expected: antigravity, codex, gemini, claude, cursor, agents, all)" >&2
      exit 2
      ;;
  esac
}

if [[ "$UNINSTALL" -eq 0 ]]; then
  if [[ ! -d "$SKILL_SRC" ]]; then
    echo "Error: skill source missing at $SKILL_SRC" >&2
    exit 1
  fi
  if [[ -f "$VALIDATOR" ]] && command -v python3 >/dev/null 2>&1; then
    python3 "$VALIDATOR" --repo "$REPO_ROOT" --skip-eval-check
  fi
fi

SELECTED=()
if [[ "$HARNESSES" == "all" ]]; then
  for h in antigravity codex gemini claude cursor agents; do
    t="$(target_for_harness "$h")"
    parent_root="$(dirname "$(dirname "$t")")"
    if [[ "$FORCE" -eq 1 ]] || [[ -d "$parent_root" ]] || [[ -d "$(dirname "$t")" ]]; then
      SELECTED+=("$h")
    fi
  done
  if [[ ${#SELECTED[@]} -eq 0 ]]; then
    SELECTED=(antigravity codex gemini)
  fi
else
  IFS=',' read -ra RAW_TARGETS <<< "$HARNESSES"
  for h in "${RAW_TARGETS[@]}"; do
    h_trimmed="${h//[[:space:]]/}"
    [[ -n "$h_trimmed" ]] || continue
    SELECTED+=("$h_trimmed")
  done
fi

if [[ ${#SELECTED[@]} -eq 0 ]]; then
  echo "No target harnesses selected."
  exit 0
fi

TIMESTAMP="$(date -u '+%Y%m%dT%H%M%SZ')"

for h in "${SELECTED[@]}"; do
  dest="$(target_for_harness "$h")"
  parent_dir="$(dirname "$dest")"

  if [[ "$UNINSTALL" -eq 1 ]]; then
    if [[ -d "$dest" ]]; then
      if [[ "$DRY_RUN" -eq 1 ]]; then
        echo "[dry-run] uninstall $h -> would remove $dest"
      else
        rm -rf "$dest"
        echo "Uninstalled $h -> removed $dest"
      fi
    else
      echo "Skipped $h -> not installed ($dest)"
    fi
    continue
  fi

  if [[ "$DRY_RUN" -eq 1 ]]; then
    if [[ -d "$dest" ]]; then
      echo "[dry-run] $h -> would back up $dest to ${dest}.bak.${TIMESTAMP} and install from $SKILL_SRC"
    else
      echo "[dry-run] $h -> would install $SKILL_SRC to $dest"
    fi
    continue
  fi

  mkdir -p "$parent_dir"
  if [[ -e "$dest" ]]; then
    backup="${dest}.bak.${TIMESTAMP}"
    mv "$dest" "$backup"
    echo "Backed up existing $h skill -> $backup"
  fi
  mkdir -p "$dest"
  cp -R "$SKILL_SRC"/. "$dest"/
  echo "Installed $h -> $dest"
done
