#!/usr/bin/env bash
set -euo pipefail

CDP_PORT="${EIGENT_CDP_PORT:-9222}"

# Launch Chromium headless with CDP in the background
chromium \
  --headless=new \
  --no-sandbox \
  --disable-gpu \
  --disable-dev-shm-usage \
  --remote-debugging-port="${CDP_PORT}" \
  --remote-debugging-address=0.0.0.0 \
  --user-data-dir=/root/.eigent/browser_profiles/cdp_brain_${CDP_PORT} \
  --no-first-run \
  --no-default-browser-check \
  about:blank &

# Wait until CDP endpoint responds (max 15 s)
until curl -sf "http://localhost:${CDP_PORT}/json/version" > /dev/null 2>&1; do
  sleep 1
done
echo "[start.sh] Chromium CDP ready on port ${CDP_PORT}"

exec python main.py
