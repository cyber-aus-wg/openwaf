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

# suite() runs inside a command list, where set -e is off: every step must
# carry its own failure check, or an earlier failure is lost.
each() {
    local rc=0 directory
    for directory in "$@"; do
        python3 -m unittest discover -s "$directory" -p 'test_*.py' || rc=1
    done
    return $rc
}

suite() {
    case "$1" in
        repository) python3 tools/verify_repository.py || return 1
                    python3 -m unittest discover -s tests/repository -p 'test_*.py' ;;
        contracts)  python3 -m unittest discover -s tests/contracts -p 'test_*.py' ;;
        appliance)  each tests/appliance/{us1,us2,us3,support,composition,evidence} ;;
        branding)   python3 -m unittest discover -s tests/administration -p 'test_*contrast.py' ;;
        gateway)    python3 -m unittest discover -s tests/protection/packaged -p 'test_*.py' ;;
        protection) each tests/protection/{us1,us2} ;;
        monitoring) if [ -d .venv/bin ]; then PATH="$PWD/.venv/bin:$PATH" each tests/monitoring/{us1,us2,us3,delivery}; else each tests/monitoring/{us1,us2,us3,delivery}; fi ;;
        maintenance) each tests/maintenance/{us1,us2,us3,activation} tests/release ;;
        administration) bash tests/administration/run.sh ;;
        website)    each tests/administration/website ;;
        wizard)     tests/006-wizard/run.sh || return 1
                    tests/006-wizard/run-browser.sh ;;
        rules)      python3 -m unittest discover -s tests/maintenance/rule_updates -p 'test_*.py' ;;
        consolidation) local crc=0; for d in baseline fixtures inventory publish context layers gateway hardening equivalence variants schedule assurance; do python3 -m unittest discover -s "tests/consolidation/$d" -p 'test_*.py' || crc=1; done; return $crc ;;
        docker)     python3 -m unittest discover -s tests/007-docker -p 'test_*.py' ;;
        verification) python3 -m unittest discover -s tests/verification -p 'test_*.py' ;;
        *)          echo "unknown suite: $1" >&2; return 2 ;;
    esac
}

(( $# )) || set -- repository contracts appliance branding gateway protection monitoring maintenance administration website docker rules consolidation wizard verification

# Every suite runs, even after one fails, so one run reports every red reason.
# A suite that reports a skipped test, an empty run or a skipped .NET test fails
# too: a skip is never a pass. Output is kept per suite for the record.
logdir="$(mktemp -d)"
trap 'rm -rf "$logdir"' EXIT
failed=()
for name in "$@"; do
    echo "== $name"
    log="$logdir/$name.log"
    rc=0
    suite "$name" >"$log" 2>&1 || rc=$?
    cat "$log"
    if (( rc == 0 )) && grep -qE '^Ran 0 tests|skipped=[1-9]|Skipped: [1-9]|Total tests: 0|No test is available' "$log"; then
        echo "suite $name: skipped or empty checks are failures" >&2
        rc=1
    fi
    if (( rc != 0 )); then
        echo "== $name FAILED (exit $rc)" >&2
        failed+=("$name")
    else
        echo "== $name passed"
    fi
done
if (( ${#failed[@]} )); then
    echo "failed suites: ${failed[*]}" >&2
    exit 1
fi
