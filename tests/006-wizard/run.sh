#!/usr/bin/env bash
# Feature 006 checks so far (US1, data contracts). Needs the .NET 10 SDK and Python with
# jsonschema. A missing tool fails the run.
set -euo pipefail
cd "$(dirname "$0")/../.."
dotnet test tests/administration/CyberAus.OpenWAF.Tests --filter 'FullyQualifiedName~Tests.Setup'
