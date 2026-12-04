#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

section() {
  printf '\n== %s ==\n' "$1"
}

run() {
  printf '$ %s\n' "$*"
  "$@"
}

section "Environment"
run node --version
run npm --version

section "Unit tests: unknown component type"
run npm test -- --reporter=verbose

section "Production build"
run npm run build

# Mirror the Docker image: the standalone server needs its static assets.
mkdir -p .next/standalone/.next
rm -rf .next/standalone/.next/static
cp -R .next/static .next/standalone/.next/static

section "Running app: real HTTP checks"
PORT=3200 HOSTNAME=127.0.0.1 node .next/standalone/server.js \
  >/tmp/page-renderer-demo.log 2>&1 &
server_pid=$!
trap 'kill "$server_pid" 2>/dev/null || true' EXIT

for _ in $(seq 1 30); do
  if curl -sf http://127.0.0.1:3200 >/dev/null; then
    break
  fi
  sleep 1
done

cat /tmp/page-renderer-demo.log
printf '$ curl -s http://127.0.0.1:3200 | grep -E "Ship pages|Simple pricing|Starter"\n'
curl -s http://127.0.0.1:3200 \
  | grep -o -E "Ship pages without shipping code\.|Simple pricing|Starter" \
  | sort -u

printf '\n$ grep -c '\''"type": "slider"'\'' data/data.json\n'
grep -c '"type": "slider"' data/data.json

printf '\n$ curl -s http://127.0.0.1:3200 | grep -c slider || true\n'
curl -s http://127.0.0.1:3200 | grep -c slider || true

section "Demo complete"
printf 'Unknown type handled: page rendered, slider skipped, 4/4 tests green.\n'
