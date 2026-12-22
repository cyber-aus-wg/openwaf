#!/usr/bin/env bash
# Install the pinned verification and build tools for OpenWAF development.
#
# Installs single static binaries into a user directory. No sudo, no package
# manager, no service changes. Each download is checked against the SHA-256
# pinned below; a mismatch stops the script before anything is installed.
#
#   tools/install-dev-tools.sh            install anything missing or at another version
#   tools/install-dev-tools.sh --check    report only, change nothing (exit 1 if incomplete)
#   PREFIX=/some/bin tools/install-dev-tools.sh
#
# To change a pin: update version, asset name and SHA-256 together from the
# upstream release's published checksum file, and review the change.
set -euo pipefail

PREFIX="${PREFIX:-$HOME/.local/bin}"
CHECK_ONLY=0
[[ "${1:-}" == "--check" ]] && CHECK_ONLY=1

if [[ "$(uname -s)" != "Linux" || "$(uname -m)" != "x86_64" ]]; then
    echo "This script pins Linux x86_64 builds only. Add pins for $(uname -sm) before using it there." >&2
    exit 2
fi

# name | version | version probe | repo | asset | sha256 | path of the binary inside the archive
TOOLS='
hugo|0.173.0|hugo version|gohugoio/hugo|hugo_extended_0.173.0_linux-amd64.tar.gz|9fbb26f0856f77526827852818a34afd336b7739cbb48a9780177741dd596f22|hugo
goss|0.4.10|goss --version|goss-org/goss|goss_0.4.10_linux_x86_64.tar.gz|26e365428946294bcec0c61d867bb3c8349f39feb3d0e6f59084e98632785cc7|goss
go-ftw|2.8.0|go-ftw --version|coreruleset/go-ftw|ftw_2.8.0_linux_amd64.tar.gz|05c764379ffe0d3ea9319b7123534720c101ced282696dfa1e385aedbe8782bd|ftw
k6|2.4.0|k6 version|grafana/k6|k6-v2.4.0-linux-amd64.tar.gz|5a5ecf23529ccf93135bc7e5b0c1cd5126ecf5f2672e22eed1556a0ab74abb87|k6-v2.4.0-linux-amd64/k6
syft|1.58.0|syft version|anchore/syft|syft_1.58.0_linux_amd64.tar.gz|8bf6b1b9f1cd0b9eaca595f8f4b45f5d2815850a5b0f78d31fac0023772d24e8|syft
trivy|0.77.0|trivy --version|aquasecurity/trivy|trivy_0.77.0_Linux-64bit.tar.gz|c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6|trivy
gitleaks|8.30.1|gitleaks version|gitleaks/gitleaks|gitleaks_8.30.1_linux_x64.tar.gz|551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb|gitleaks
restic|0.20.0|restic version|restic/restic|restic_0.20.0_linux_amd64.bz2|0ccd9fa7885074a24603b051e01bf9bd8b5e45d6a1791e9d9887e9e9372107f7|-
'

# Tools the host must already provide. Reported, never installed here.
HOST_TOOLS="git python3 pytest docker dotnet curl openssl dig ss jq"

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
missing=0

has_version() {  # name, version, probe
    local bin="$PREFIX/$1"
    [[ -x "$bin" ]] || return 1
    local probe="${3#* }"
    "$bin" $probe 2>&1 | grep -qF "$2"
}

install_tool() {  # name version repo asset sha inner
    local name="$1" version="$2" repo="$3" asset="$4" sha="$5" inner="$6"
    local tag="v$version" file="$work/$asset" out="$work/$name.bin"
    echo "  downloading $asset"
    curl -fsSL --retry 3 -o "$file" "https://github.com/$repo/releases/download/$tag/$asset"
    echo "$sha  $file" | sha256sum --check --quiet - || {
        echo "  CHECKSUM MISMATCH for $asset; nothing installed for $name" >&2
        return 1
    }
    case "$asset" in
        *.tar.gz) tar -xzf "$file" -C "$work" "$inner" && mv "$work/$inner" "$out" ;;
        *.bz2)    bzip2 -dc "$file" > "$out" ;;
        *)        echo "  unknown archive type: $asset" >&2; return 1 ;;
    esac
    install -m 0755 "$out" "$PREFIX/$name"
}

mkdir -p "$PREFIX"
echo "Pinned tools in $PREFIX"
while IFS='|' read -r name version probe repo asset sha inner; do
    [[ -z "$name" ]] && continue
    if has_version "$name" "$version" "$probe"; then
        printf '  %-8s %-9s ok\n' "$name" "$version"
    elif (( CHECK_ONLY )); then
        printf '  %-8s %-9s MISSING or different version\n' "$name" "$version"
        missing=1
    else
        printf '  %-8s %-9s installing\n' "$name" "$version"
        install_tool "$name" "$version" "$repo" "$asset" "$sha" "$inner"
        has_version "$name" "$version" "$probe" || { echo "  $name did not report $version after install" >&2; missing=1; }
    fi
done <<< "$TOOLS"

echo "Host tools (install with your package manager if missing)"
for tool in $HOST_TOOLS; do
    if command -v "$tool" >/dev/null 2>&1; then
        printf '  %-8s ok\n' "$tool"
    else
        printf '  %-8s MISSING\n' "$tool"
        missing=1
    fi
done
if command -v docker >/dev/null 2>&1; then
    docker compose version >/dev/null 2>&1 && echo "  compose  ok" || { echo "  compose  MISSING (Docker Compose plugin)"; missing=1; }
    docker info >/dev/null 2>&1 || echo "  note: the Docker daemon is not reachable as this user"
fi

case ":$PATH:" in
    *":$PREFIX:"*) ;;
    *) echo "Add $PREFIX to PATH to use the installed tools." ;;
esac

exit "$missing"
