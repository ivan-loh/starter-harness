#!/bin/sh
# Sync built template distributions into local sibling repos (starter-harness-{minimal,balanced,full}).
# Usage: sh scripts/sync.sh [--dry-run] [--allow-dirty-templates] [--force] [--siblings-dir /path/to/parent]
set -eu

CALLER_PWD=$(pwd)
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)

DRY_RUN=0
ALLOW_DIRTY_TEMPLATES=0
FORCE=0
SIBLINGS_ARG=""

while [ "$#" -gt 0 ]; do
  case "$1" in
    --dry-run)               DRY_RUN=1; shift ;;
    --allow-dirty-templates) ALLOW_DIRTY_TEMPLATES=1; shift ;;
    --force)                 FORCE=1; shift ;;
    --siblings-dir)
      shift
      [ "$#" -gt 0 ] || { printf 'Missing value for --siblings-dir\n' >&2; exit 2; }
      SIBLINGS_ARG="$1"
      shift
      ;;
    *)
      printf 'Usage: sh %s [--dry-run] [--allow-dirty-templates] [--force] [--siblings-dir DIR]\n' "$0" >&2
      exit 2
      ;;
  esac
done

if [ -n "$SIBLINGS_ARG" ]; then
  SIBLINGS_DIR=$(CDPATH='' cd -- "$CALLER_PWD" && CDPATH='' cd -- "$SIBLINGS_ARG" && pwd)
else
  SIBLINGS_DIR=$(CDPATH='' cd -- "$ROOT/.." && pwd)
fi

cd -- "$ROOT"

command -v python3 >/dev/null 2>&1 || { printf 'FAIL: python3 is required.\n' >&2; exit 1; }
command -v rsync >/dev/null 2>&1 || { printf 'FAIL: rsync is required.\n' >&2; exit 1; }

if [ "$FORCE" -ne 1 ] && [ "$DRY_RUN" -ne 1 ] && [ "$ALLOW_DIRTY_TEMPLATES" -ne 1 ]; then
  if [ -n "$(git status --porcelain -- templates/)" ]; then
    printf 'ABORT: Uncommitted edits in templates/. Commit them first (or pass --allow-dirty-templates for QA preview / --force).\n' >&2
    exit 1
  fi
fi

# Atomic preflight across all 3 siblings BEFORE building or mutating anything
for tier in minimal balanced full; do
  TARGET="$SIBLINGS_DIR/starter-harness-$tier"
  if [ ! -e "$TARGET/.git" ]; then
    printf 'FAIL: Sibling git repo not found: %s\n' "$TARGET" >&2
    exit 1
  fi

  if [ "$FORCE" -ne 1 ] && [ "$DRY_RUN" -ne 1 ]; then
    CUR_BRANCH=$(git -C "$TARGET" symbolic-ref --short HEAD 2>/dev/null || true)
    case "$CUR_BRANCH" in
      ""|main|master)
        printf 'ABORT: %s is on "%s" (detached/default branch). Checkout a feature branch or pass --force.\n' "$TARGET" "${CUR_BRANCH:-HEAD}" >&2
        exit 1
        ;;
    esac
    if [ -n "$(git -C "$TARGET" status --porcelain)" ]; then
      printf 'ABORT: %s has uncommitted changes. Commit/stash them or re-run with --force.\n' "$TARGET" >&2
      exit 1
    fi
  fi

  if [ "$FORCE" -ne 1 ]; then
    TRAILER=$(git -C "$TARGET" log -1 --format='%(trailers:key=Synced-From,valueonly)')
    case "$TRAILER" in
      *"ivan-loh/starter-harness@"*) ;;
      *)
        printf 'ABORT: %s HEAD was not produced by sync.sh (missing Synced-From trailer). Inspect or re-run with --force.\n' "$TARGET" >&2
        exit 1
        ;;
    esac
  fi
done

python3 scripts/validate.py

SRC_SHA=$(git rev-parse HEAD)

if [ "$DRY_RUN" -eq 1 ]; then
  TMP_OUT=$(mktemp -d)
  trap 'rm -rf "$TMP_OUT"' EXIT
  python3 scripts/build.py --out "$TMP_OUT"
  for tier in minimal balanced full; do
    TARGET="$SIBLINGS_DIR/starter-harness-$tier"
    printf '=== DRY-RUN: starter-harness-%s ===\n' "$tier"
    rsync -ainO --delete --exclude='.git' -- "$TMP_OUT/$tier/" "$TARGET/"
  done
  exit 0
fi

python3 scripts/build.py

for tier in minimal balanced full; do
  TARGET="$SIBLINGS_DIR/starter-harness-$tier"
  rsync -a --delete --exclude='.git' -- "$ROOT/dist/$tier/" "$TARGET/"
  printf 'Synced dist/%s -> %s (source %s)\n' "$tier" "$TARGET" "$SRC_SHA"
done

python3 scripts/validate.py --check-siblings "$SIBLINGS_DIR"
printf '\nInclude this git trailer as the final paragraph when committing changed sibling repos:\n  Synced-From: ivan-loh/starter-harness@%s\n' "$SRC_SHA"
