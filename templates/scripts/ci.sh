#!/usr/bin/env bash
# The one command that must pass before a pull request merges. CI runs exactly this; run it before every push.
# Replace the examples with this project's real checks (tests, lint, type check, build).
set -euo pipefail
cd "$(dirname "$0")/.."

# Examples:
#   swift test
#   npm ci && npm test && npm run lint
#   python3 -m pip install -r requirements.txt && python3 -m pytest

echo "scripts/ci.sh has no checks yet: add this project's tests here." >&2
exit 1
