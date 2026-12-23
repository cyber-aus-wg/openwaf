#!/usr/bin/env bash
# The one entry point for every test suite, used locally and in CI.
#
#   tools/test.sh                    all suites
#   tools/test.sh repository         one or more named suites
#
# Tool needs: appliance, gateway, protection, monitoring: Docker with Compose and
# OpenSSL; maintenance: OpenSSL and restic; administration: see
# tests/administration/run.sh; website: the pinned Hugo. Host tests (tests/appliance/host) use the test VM
# and are run separately.
# A missing tool or dependency fails the suite; nothing is skipped silently.
set -euo pipefail
cd "$(dirname "$0")/.."

each() {
    for directory in "$@"; do
        python3 -m unittest discover -s "$directory" -p 'test_*.py'
    done
}

suite() {
    case "$1" in
        repository) python3 tools/verify_repository.py
                    python3 -m unittest discover -s tests/repository -p 'test_*.py' ;;
        contracts)  python3 -m unittest discover -s tests/contracts -p 'test_*.py' ;;
        appliance)  each tests/appliance/{us1,us2,us3,support,composition} ;;
        branding)   python3 -m unittest discover -s tests/administration -p 'test_*contrast.py' ;;
        gateway)    python3 -m unittest discover -s tests/protection/packaged -p 'test_*.py' ;;
        protection) each tests/protection/{us1,us2} ;;
        monitoring) each tests/monitoring/{us1,us2,us3,delivery} ;;
        maintenance) each tests/maintenance/{us1,us2,us3,activation} tests/release ;;
        administration) bash tests/administration/run.sh ;;
        website)    each tests/administration/website ;;
        docker)     python3 -m unittest discover -s tests/007-docker -p 'test_*.py' ;;
        *)          echo "unknown suite: $1" >&2; return 2 ;;
    esac
}

(( $# )) || set -- repository contracts appliance branding gateway protection monitoring maintenance administration website docker
for name in "$@"; do
    echo "== $name"
    suite "$name"
done
