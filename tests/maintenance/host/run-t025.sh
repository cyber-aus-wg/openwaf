#!/usr/bin/env bash
# T025 (BAK-10) on a disposable test VM. Synthetic data only.
#
#   REPLICA_NAME=b005 tests/maintenance/host/run-t025.sh
#
# Resets that VM to its 'clean' snapshot, installs tools/contracts.py, tools/recovery/, schemas/
# and the backup unit, runs the guest as root and copies the results into
# evidence/maintenance/t025-<replica>-<UTC stamp>/. Never touches another VM.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../../.." && pwd)"
replica="${REPLICA_NAME:?set REPLICA_NAME to a replica this run may reset}"
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
out="$root/evidence/maintenance/t025-$replica-$stamp"
stage="$(mktemp -d)"
trap 'rm -rf "$stage"' EXIT
mkdir -p "$out"

ssh_vm() { REPLICA_NAME="$replica" "$root/tools/replica.sh" ssh "$@"; }

mkdir -p "$stage/opt/tools/recovery" "$stage/etc"
cp "$root/tools/contracts.py" "$stage/opt/tools/"
cp "$root/tools/recovery/recovery.py" "$root/tools/recovery/backup_job.py" "$stage/opt/tools/recovery/"
cp -r "$root/schemas" "$stage/opt/"
cp "$root/deploy/debian/systemd/openwaf-backup.service" "$stage/etc/"
cp "$root/deploy/debian/sysusers.d/openwaf-backup.conf" "$stage/etc/"
cp "$here/t025_backup_guest.py" "$stage/"
cp "$(command -v restic)" "$stage/restic"

REPLICA_NAME="$replica" "$root/tools/replica.sh" reset clean
tar -C "$stage" -cf - . | ssh_vm 'mkdir -p ~/t025 && tar -C ~/t025 -xf -'
ssh_vm 'cd ~/t025 && sudo install -m 0755 restic /usr/local/bin/restic &&
    sudo mkdir -p /opt/openwaf /etc/sysusers.d && sudo cp -r opt/. /opt/openwaf/ &&
    sudo chown -R root:root /opt/openwaf && sudo chmod -R a+rX /opt/openwaf &&
    sudo install -m 0644 etc/openwaf-backup.service /etc/systemd/system/ &&
    sudo install -m 0644 etc/openwaf-backup.conf /etc/sysusers.d/'

rc=0
ssh_vm 'sudo python3 -I /home/openwaf/t025/t025_backup_guest.py /home/openwaf/t025/out' > "$out/guest.log" 2>&1 || rc=$?
cat "$out/guest.log"
for name in results.json backup-manifest.json backup-alert.json last-complete.json unit-journal.txt; do
    ssh_vm "sudo cat /home/openwaf/t025/out/$name" > "$out/$name" 2>/dev/null || true
done
ssh_vm 'uname -r; python3 -V' > "$out/vm-versions.txt" 2>&1 || true
echo "evidence: $out (guest exit $rc)"
exit "$rc"
