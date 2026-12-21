#!/bin/sh
set -eu
cd "$HOME/.config/opencode/extensions/private-memory"

if ! command -v npm >/dev/null 2>&1; then
  echo "OpenCode memory needs npm. Install Node.js and run yadm bootstrap again." >&2
  exit 1
fi

stamp=node_modules/.yadm-package-lock.json
if cmp -s package-lock.json "$stamp" && npm ls --all --omit=dev --ignore-scripts --offline >/dev/null 2>&1; then
  exit 0
fi

npm ci --ignore-scripts --omit=dev --no-audit --no-fund
cp package-lock.json "$stamp"
