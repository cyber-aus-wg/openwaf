#!/usr/bin/env bash
# Feature 006 card tests in Chromium. Needs the .NET 10 SDK, python3 and Playwright's Chromium.
# A missing tool or host fails the run. The card host is a test-only build and is never released.
set -euo pipefail
cd "$(dirname "$0")/../.."
out="$(mktemp -d "${TMPDIR:-/tmp}/openwaf-setup-host.XXXXXX")"
trap 'for pid in ${server:-} ${product:-}; do kill "$pid" 2>/dev/null || true; done; rm -rf "$out"' EXIT
dotnet publish tests/006-wizard/host -c Release -o "$out/publish" --nologo
port="${OPENWAF_SETUP_PORT:-5071}"
python3 tests/006-wizard/serve.py "$out/publish/wwwroot" "$port" >"$out/server.log" 2>&1 &
server=$!
# The product web app, served with no setup API, to check what the real /setup mount does.
dotnet publish src/CyberAus.OpenWAF.Web -c Release -o "$out/product" --nologo
python3 tests/006-wizard/serve.py "$out/product/wwwroot" "$((port + 1))" >"$out/product.log" 2>&1 &
product=$!
sleep 1
OPENWAF_SETUP_PRODUCT_URL="http://127.0.0.1:$((port + 1))" OPENWAF_SETUP_URL="http://127.0.0.1:$port" dotnet test tests/006-wizard/browser --nologo "$@"
