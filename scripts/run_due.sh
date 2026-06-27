#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DATA_DIR="$ROOT_DIR/data"
STAMP_FILE="$DATA_DIR/last_due_run"
PYTHON_BIN="$ROOT_DIR/.venv/bin/python"

mkdir -p "$DATA_DIR"

if [[ ! -x "$PYTHON_BIN" ]]; then
  PYTHON_BIN="$(command -v python3)"
fi

now="$(date +%s)"
if [[ -f "$STAMP_FILE" ]]; then
  last="$(cat "$STAMP_FILE")"
  two_days=$((2 * 24 * 60 * 60))
  if [[ "$last" =~ ^[0-9]+$ ]] && (( now - last < two_days )); then
    echo "Not due yet."
    exit 0
  fi
fi

cd "$ROOT_DIR"
PYTHONPATH="$ROOT_DIR/src" "$PYTHON_BIN" -m job_search_agent
date +%s > "$STAMP_FILE"
