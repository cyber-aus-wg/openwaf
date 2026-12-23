#!/usr/bin/env bash
# All feature 003 checks. Needs the .NET 10 SDK, Hugo, Docker with Compose,
# curl, OpenSSL, python3 with PyYAML and jsonschema, and Playwright's Chromium.
# A missing tool fails the run.
set -euo pipefail
cd "$(dirname "$0")/../.."
dotnet test tests/administration/CyberAus.OpenWAF.Tests
python3 -m unittest discover -s tests/administration/us1
python3 -m unittest discover -s tests/administration/us2
python3 -m unittest discover -s tests/administration/us3
python3 -m unittest discover -s tests/administration/access-coverage
python3 -m unittest discover -s tests/administration/access
dotnet build tests/administration/CyberAus.OpenWAF.BrowserTests
# Once built: pwsh tests/administration/CyberAus.OpenWAF.BrowserTests/bin/Debug/net10.0/playwright.ps1 install chromium
python3 tests/administration/access/rig.py run dotnet test tests/administration/CyberAus.OpenWAF.BrowserTests --no-build
