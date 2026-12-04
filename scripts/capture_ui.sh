#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

PORT="${PORT:-3201}"
OUT="${1:-docs/ui.png}"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"

if [[ ! -x "$CHROME" ]]; then
  CHROME="$(command -v google-chrome || command -v chromium || true)"
fi

if [[ -z "${CHROME:-}" || ! -x "$CHROME" ]]; then
  echo "Chrome/Chromium not found. Set CHROME=/path/to/chrome." >&2
  exit 1
fi

if [[ ! -f .next/standalone/server.js ]]; then
  npm run build
fi

# Mirror the Docker image: the standalone server needs its static assets.
mkdir -p .next/standalone/.next
rm -rf .next/standalone/.next/static
cp -R .next/static .next/standalone/.next/static

PORT="$PORT" HOSTNAME=127.0.0.1 node .next/standalone/server.js \
  >/tmp/page-renderer-shot.log 2>&1 &
server_pid=$!
profile="$(mktemp -d)"
trap 'kill "$server_pid" 2>/dev/null || true; rm -rf "$profile"' EXIT

for _ in $(seq 1 30); do
  if curl -sf "http://127.0.0.1:$PORT" >/dev/null; then
    break
  fi
  sleep 1
done

"$CHROME" \
  --headless=new \
  --disable-gpu \
  --hide-scrollbars \
  --no-first-run \
  --no-default-browser-check \
  --user-data-dir="$profile" \
  --force-device-scale-factor=1 \
  --window-size=1280,920 \
  --screenshot="$PWD/$OUT" \
  "http://127.0.0.1:$PORT"

ls -lh "$OUT"
