#!/usr/bin/env bash
# BAK-12 (T037) on a fresh disposable VM. Synthetic set and synthetic targets only.
#
#   REPLICA_NAME=b005 tests/maintenance/recovery/host/run-t037.sh
#
# Provisions a fresh VM (that replica reset to its 'clean' snapshot), carries over the restore
# job, restic and a repository holding a set made on this workstation, and runs the job there for a
# sound set, a corrupt set and a set older than its recovery point. Never touches another VM.
# The incident is declared before provisioning, so elapsed time includes it.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../../../.." && pwd)"
replica="${REPLICA_NAME:?set REPLICA_NAME to a replica this run may reset}"
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
incident="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
out="$root/evidence/maintenance/t037-$replica-$stamp"
stage="$(mktemp -d)"
trap 'rm -rf "$stage"' EXIT
mkdir -p "$out" "$stage/tools/recovery"

ssh_vm() { REPLICA_NAME="$replica" "$root/tools/replica.sh" ssh "$@"; }

python3 -I "$here/t037_set.py" "$stage"
python3 - "$stage" "$incident" <<'PY'
import json, pathlib, sys
for path in pathlib.Path(sys.argv[1]).glob("*.config.json"):
    path.write_text(json.dumps({**json.loads(path.read_text()), "incident": sys.argv[2]}))
PY
cp "$root/tools/contracts.py" "$stage/tools/"
cp "$root/tools/recovery/recovery.py" "$root/tools/recovery/restore_job.py" "$stage/tools/recovery/"
cp -r "$root/schemas" "$stage/"
cp "$(command -v restic)" "$stage/restic"
rm -rf "$stage/site" "$stage/export"

echo "== provision a fresh VM"
REPLICA_NAME="$replica" "$root/tools/replica.sh" reset clean
tar -C "$stage" -cf - . | ssh_vm 'mkdir -p ~/t037 && tar -C ~/t037 -xf - && chmod 755 ~/t037/restic'

rc=0
for name in sound corrupt too-old; do
    code=0
    ssh_vm "cd ~/t037 && PATH=\$HOME/t037:\$PATH python3 -I tools/recovery/restore_job.py $name.config.json" \
        > "$out/$name.log" 2>&1 || code=$?
    echo "$name exit=$code $(cat "$out/$name.log")" | tee -a "$out/summary.txt"
    ssh_vm "cat ~/t037/state-$name/disaster-recovery-report.json" > "$out/$name-report.json" 2>/dev/null || true
    ssh_vm "ls ~/t037/state-$name" > "$out/$name-state.txt" 2>/dev/null || true
done
ssh_vm 'uname -r; cat /etc/debian_version; ~/t037/restic version' > "$out/vm-versions.txt" 2>&1 || true

python3 -I - "$out" <<'PY' || rc=1
import json, pathlib, sys
out = pathlib.Path(sys.argv[1])
want = {"sound": (True, []), "corrupt": (False, ["CORRUPT_MEMBER:policy"]), "too-old": (False, ["DATA_TOO_OLD"])}
bad = 0
for name, expected in want.items():
    report = json.loads((out / f"{name}-report.json").read_text())
    admitted = "admit-command-ran" in (out / f"{name}-state.txt").read_text()
    ok = (report["admit"], report["reasons"]) == expected and admitted == expected[0]
    bad += not ok
    print("PASS" if ok else "FAIL", name, report["reasons"], "elapsed", report["elapsedSeconds"],
          "dataAge", report["dataAgeSeconds"])
sys.exit(bad)
PY
echo "evidence: $out (exit $rc)"
exit "$rc"
