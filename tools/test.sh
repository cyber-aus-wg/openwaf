#!/usr/bin/env bash
# The one entry point for every test suite, used locally and in CI.
#
#   tools/test.sh                    all suites
#   tools/test.sh repository         one or more named suites
#
# A missing tool or dependency fails the suite; nothing is skipped silently.
set -euo pipefail
cd "$(dirname "$0")/.."

suite() {
    case "$1" in
        repository) python3 tools/verify_repository.py
                    python3 -m unittest discover -s tests/repository -p 'test_*.py' ;;
        contracts)  python3 -m unittest discover -s tests/contracts -p 'test_*.py' ;;
        appliance)  python3 -m unittest discover -s tests/appliance/us1 -p 'test_*.py' ;;
        branding)   python3 -m unittest discover -s tests/administration -p 'test_*contrast.py' ;;
        gateway)    python3 -m unittest discover -s tests/protection/packaged -p 'test_*.py' ;;
        *)          echo "unknown suite: $1" >&2; return 2 ;;
    esac
}

(( $# )) || set -- repository contracts appliance branding gateway
for name in "$@"; do
    echo "== $name"
    suite "$name"
done
