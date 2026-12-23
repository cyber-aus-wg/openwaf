#!/usr/bin/env bash
# T027 (TEST-BAK-10) on a disposable test VM. Synthetic data only.
#
#   REPLICA_NAME=b005 tests/maintenance/host/run-t027.sh
#
# Streams tools/contracts.py, tools/recovery/, schemas/ and the guest into the VM,
# runs the guest there with the host's restic binary, and copies the results into
# evidence/maintenance/t027-<replica>-<UTC stamp>/. Never touches another VM.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../../.." && pwd)"
replica="${REPLICA_NAME:-default}"
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
out="$root/evidence/maintenance/t027-$replica-$stamp"
stage="$(mktemp -d)"
trap 'rm -rf "$stage"' EXIT
mkdir -p "$out"

ssh_vm() { REPLICA_NAME="$replica" "$root/tools/replica.sh" ssh "$@"; }

restic_path="$(command -v restic)"
mkdir -p "$stage/tools/recovery"
cp "$root/tools/contracts.py" "$stage/tools/"
cp "$root/tools/recovery/recovery.py" "$root/tools/recovery/backup_job.py" "$stage/tools/recovery/"
cp -r "$root/schemas" "$stage/"
cp "$here/t027_backup_guest.py" "$stage/"

echo "== copy sources into the replica ($replica)"
tar -C "$stage" -cf - . | ssh_vm 'rm -rf ~/t027 && mkdir -p ~/t027 && tar -C ~/t027 -xf -'
ssh_vm 'mkdir -p ~/bin' < "$restic_path"
ssh_vm 'cat > ~/bin/restic && chmod 700 ~/bin/restic' < "$restic_path"

echo "== run the guest"
rc=0
ssh_vm 'export PATH=$HOME/bin:$PATH; cd ~/t027 && python3 -I t027_backup_guest.py ~/t027' \
    > "$out/guest.log" 2>&1 || rc=$?
cat "$out/guest.log"

echo "== collect results"
for name in results.json backup-manifest.json backup-alert.json last-complete.json; do
    ssh_vm "cat ~/t027/out/$name" > "$out/$name" 2>/dev/null || true
done
ssh_vm 'export PATH=$HOME/bin:$PATH; cd ~/t027 && restic --no-cache -r ~/t027/repo --password-file ~/t027/password snapshots --json' \
    > "$out/restic-snapshots.json" 2>/dev/null || true
ssh_vm 'uname -a; cat /etc/debian_version; python3 -V; ~/bin/restic version' > "$out/vm-versions.txt" 2>&1 || true
echo "evidence: $out (guest exit $rc)"
exit "$rc"
