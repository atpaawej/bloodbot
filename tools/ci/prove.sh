#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
BINARY="$ROOT/build/bloodbot"

if [[ ! -x "$BINARY" ]]; then
  echo "ERROR: $BINARY not found or not executable." >&2
  echo "Hint: build it first with: blood build bloodbot.main -o build/bloodbot" >&2
  exit 1
fi

exec python3 "$ROOT/tools/ci/prove.py" --binary "$BINARY" "$@"
