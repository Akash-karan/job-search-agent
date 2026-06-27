#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="$ROOT_DIR/.venv/bin/python"

if [[ ! -x "$PYTHON_BIN" ]]; then
  PYTHON_BIN="$(command -v python3)"
fi

CRON_LINE="TZ=Asia/Kolkata
0 9 */2 * * cd '$ROOT_DIR' && PYTHONPATH='$ROOT_DIR/src' '$PYTHON_BIN' -m job_search_agent >> '$ROOT_DIR/data/cron.log' 2>&1"

(crontab -l 2>/dev/null | grep -v "job_search_agent"; printf "%s\n" "$CRON_LINE") | crontab -
echo "Installed cron job for every 2 days at 09:00 IST."
