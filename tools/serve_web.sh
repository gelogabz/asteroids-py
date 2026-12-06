#!/usr/bin/env bash
# Serve the built web version locally, so you can play it in a browser.
#
#   ./tools/build_web.sh      # build first
#   ./tools/serve_web.sh      # then open http://127.0.0.1:8000
#
# IMPORTANT: this binds to 127.0.0.1, not "localhost". pygbag's loader rewrites
# its CDN to the local server only when the hostname is exactly "localhost",
# which makes the page wait for files that are not there (it looks frozen). Any
# other hostname uses pygbag's public CDN — the same reason GitHub Pages works.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORT="${1:-8000}"

if [[ ! -f "$ROOT/build/web/index.html" ]]; then
  echo "No web build found. Run ./tools/build_web.sh first." >&2
  exit 1
fi

echo "Serving Deep Field at:  http://127.0.0.1:$PORT   (use 127.0.0.1, not localhost)"
echo "Press Ctrl+C to stop."
cd "$ROOT/build/web"
python3 -m http.server "$PORT" --bind 127.0.0.1
