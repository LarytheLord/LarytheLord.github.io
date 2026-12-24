#!/bin/sh
# Render tools/og.html to og.png (1200x627) with headless Chrome. Run: sh tools/make_og.sh
# CHROME overrides the browser path. The temporary server stops when the script ends.
cd "$(dirname "$0")/.." || exit 1
CHROME=${CHROME:-"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"}
PORT=${PORT:-8765}
tmp=$(mktemp -d)
python3 -m http.server "$PORT" --bind 127.0.0.1 >/dev/null 2>&1 &
srv=$!
trap 'kill $srv 2>/dev/null; rm -rf "$tmp"' EXIT
sleep 1
kill -0 $srv 2>/dev/null || { echo "could not start a server on port $PORT"; exit 1; }
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --blink-settings=preferredColorScheme=1 --force-device-scale-factor=1 \
  --user-data-dir="$tmp" --window-size=1200,627 --virtual-time-budget=5000 \
  --screenshot="$PWD/og.png" "http://127.0.0.1:$PORT/tools/og.html"
