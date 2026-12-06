#!/usr/bin/env bash
# Build the browser (pygbag / WebAssembly) version of Deep Field.
#
# pygbag packages every file under the app folder, so building in place would
# drag in .venv, tests and tools. We stage only the game files into build/app,
# run pygbag there, and lift the result to build/web.
#
# Usage:  ./tools/build_web.sh
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
STAGE="$ROOT/build/app"
PYGBAG="$ROOT/.venv/bin/pygbag"

if [[ ! -x "$PYGBAG" ]]; then
  echo "pygbag not found. Run: uv sync" >&2
  exit 1
fi

rm -rf "$ROOT/build"
mkdir -p "$STAGE"

cp "$ROOT"/*.py "$STAGE"/
cp -r "$ROOT/assets" "$STAGE/assets"

echo "Building WebAssembly bundle from $STAGE ..."
( cd "$STAGE" && "$PYGBAG" --build . )

rm -rf "$ROOT/build/web"
mv "$STAGE/build/web" "$ROOT/build/web"
rm -rf "$STAGE"

echo
echo "Done. Serve it with:  python3 -m http.server 8000 --directory build/web"
echo "Then open http://localhost:8000"
