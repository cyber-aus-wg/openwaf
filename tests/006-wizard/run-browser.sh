#!/usr/bin/env bash
# Feature 006 card tests in Chromium. Needs the .NET 10 SDK, python3 and Playwright's Chromium.
# A missing tool or host fails the run. The card host is a test-only build and is never released.
set -euo pipefail
cd "$(dirname "$0")/../.."
out="$(mktemp -d "${TMPDIR:-/tmp}/openwaf-setup-host.XXXXXX")"
trap 'kill "${server:-0}" 2>/dev/null || true; rm -rf "$out"' EXIT
dotnet publish tests/006-wizard/host -c Release -o "$out/publish" --nologo
port="${OPENWAF_SETUP_PORT:-5071}"
python3 tests/006-wizard/serve.py "$out/publish/wwwroot" "$port" >"$out/server.log" 2>&1 &
server=$!
sleep 1
OPENWAF_SETUP_URL="http://127.0.0.1:$port" dotnet test tests/006-wizard/browser --nologo "$@"
