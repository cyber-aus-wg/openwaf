#!/usr/bin/env bash
# T028 and T030 (VUL-11) on a disposable test VM. Synthetic advisories; real Trivy scans.
#
#   REPLICA_NAME=b005 tests/maintenance/host/run-t030.sh IMAGE@sha256:...
#
# Resets that VM to 'clean', installs tools/, ops/systemd/, this workstation's trivy binary and
# vulnerability database, runs the guest, and then acts as the monitor outside the appliance:
# it fetches the coverage file and runs `assess.py overdue` here. The VM pulls the image itself.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../../.." && pwd)"
replica="${REPLICA_NAME:?set REPLICA_NAME to a replica this run may reset}"
image="${1:?give an image reference pinned by digest}"
[[ "$image" =~ ^[a-z0-9./_-]+@sha256:[0-9a-f]{64}$ ]] || { echo "image must be name@sha256:digest" >&2; exit 2; }
db="${TRIVY_CACHE_DIR:-$HOME/.cache/trivy}/db"
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
out="$root/evidence/maintenance/t030-$replica-$stamp"
mkdir -p "$out"

ssh_vm() { REPLICA_NAME="$replica" "$root/tools/replica.sh" ssh "$@"; }

REPLICA_NAME="$replica" "$root/tools/replica.sh" reset clean
ssh_vm 'mkdir -p ~/t030'
tar -C "$root" --exclude=__pycache__ -cf - tools/contracts.py schemas tools/maintenance/assessment \
    tools/maintenance/selection ops/systemd \
    | ssh_vm 'tar -C ~/t030 -xf -'
ssh_vm 'cat > ~/t030/guest.py' < "$here/t030_assessment_guest.py"
ssh_vm 'sudo install -m 0755 /dev/stdin /usr/local/bin/trivy' < "$(command -v trivy)"
ssh_vm 'sudo mkdir -p /var/lib/openwaf/maintenance/trivy/db && sudo chmod 700 /var/lib/openwaf/maintenance'
tar -C "$db" -cf - trivy.db metadata.json | ssh_vm 'sudo tar --no-same-owner -C /var/lib/openwaf/maintenance/trivy/db -xf -'
# The image filesystem holds Java archives, so the Java database is a prerequisite too (NOTES, 001/005).
ssh_vm 'sudo mkdir -p /var/lib/openwaf/maintenance/trivy/java-db'
tar -C "${db%/db}/java-db" -cf - trivy-java.db metadata.json |
    ssh_vm 'sudo tar --no-same-owner -C /var/lib/openwaf/maintenance/trivy/java-db -xf -'
ssh_vm 'cd ~/t030 && sudo mkdir -p /opt/openwaf && sudo cp -r tools schemas /opt/openwaf/ &&
    sudo chown -R root:root /opt/openwaf && sudo chmod -R a+rX /opt/openwaf &&
    sudo install -m 0644 ops/systemd/* /etc/systemd/system/'

rc=0
ssh_vm "sudo python3 -I /home/openwaf/t030/guest.py /home/openwaf/t030/out $image" > "$out/guest.log" 2>&1 || rc=$?
cat "$out/guest.log"
for name in results.json scan-coverage.json scan-coverage-final.json assessment.json unit-journal.txt; do
    ssh_vm "sudo cat /home/openwaf/t030/out/$name" > "$out/$name" 2>/dev/null || true
done

echo "== monitor outside the appliance (the VM's timer is stopped)"
monitor() {
    local code=0
    python3 -I "$root/tools/maintenance/assessment/assess.py" overdue "$out/assessment.json" \
        "$out/scan-coverage-final.json" --now "$1" >> "$out/monitor.log" || code=$?
    echo "now=$1 exit=$code $(tail -1 "$out/monitor.log")" | tee -a "$out/monitor-summary.txt"
    return "$code"
}
due="$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["nextAssessmentDueAt"])' "$out/scan-coverage-final.json")"
late="$(date -u -d "$due + 1 second" +%Y-%m-%dT%H:%M:%SZ)"
monitor "$due" || { echo "FAIL monitor alerted before the due time"; rc=1; }
if monitor "$late"; then echo "FAIL monitor did not flag the stopped timer"; rc=1; else echo "PASS overdue assets flagged"; fi
echo "evidence: $out (exit $rc)"
exit "$rc"
