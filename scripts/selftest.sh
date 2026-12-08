#!/bin/bash
# Run the site's in-page self-test in headless Chrome.
# Usage: scripts/selftest.sh [extra query, e.g. "&nodata"] [width] [height]
# Set RM=1 to force prefers-reduced-motion. Prints the result block; exits 0 on PASS.
set -u
cd "$(dirname "$0")/../docs" || exit 2
EXTRA="${1:-}"; W="${2:-1280}"; H="${3:-800}"
PORT=$((20000 + RANDOM % 20000))
python3 -m http.server "$PORT" --bind 127.0.0.1 >/dev/null 2>&1 &
SRV=$!
trap 'kill $SRV 2>/dev/null' EXIT
sleep 0.6
PROFILE=$(mktemp -d)
OUT=$("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu ${RM:+--force-prefers-reduced-motion} \
  --user-data-dir="$PROFILE" --window-size="$W,$H" --virtual-time-budget=120000 --run-all-compositor-stages-before-draw \
  --dump-dom "http://127.0.0.1:$PORT/?selftest$EXTRA#feed" 2>/dev/null)
rm -rf "$PROFILE"
RES=$(printf '%s' "$OUT" | python3 -c 'import sys,re,html;m=re.search(r"<pre id=\"selftest-out\"[^>]*>(.*?)</pre>",sys.stdin.read(),re.S);print(html.unescape(m.group(1)) if m else "NO RESULT (self-test did not finish)")')
echo "[$W x $H ${EXTRA:-live}${RM:+ reduced-motion}] $RES"
case "$RES" in PASS*) exit 0;; *) exit 1;; esac
