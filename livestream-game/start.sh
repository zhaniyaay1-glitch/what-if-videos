#!/bin/sh
# macOS and Linux: sh start.sh
cd "$(dirname "$0")" || exit 1
command -v node >/dev/null || { echo "Install Node.js LTS from https://nodejs.org first."; exit 1; }
[ -d node_modules ] || npm install --omit=dev --ignore-scripts || exit 1
exec node server.js
