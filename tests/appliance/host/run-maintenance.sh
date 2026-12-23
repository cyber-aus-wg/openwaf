#!/usr/bin/env bash
# The 005 host jobs on a dedicated test VM (snapshot "base"). Needs OpenSSL here.
#
#   run-maintenance.sh TRIVY_ARCHIVE TRIVY_CACHE_DIR [EVIDENCE_DIR]
#
# TRIVY_ARCHIVE is the pinned release tarball; TRIVY_CACHE_DIR holds db/ (less than
# 24 hours old) and java-db/, which images containing Java archives need.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../../.." && pwd)"
export REPLICA_NAME="${REPLICA_NAME:-a001}"
vm="$root/tools/replica.sh"
archive="$1" cache="$2"
out="${3:-$root/evidence/fixture-a/001-maintenance-$(date -u +%Y%m%dT%H%M%SZ)}"
mkdir -p "$out"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
python3 "$here/activation_material.py" "$work/material"

"$vm" reset base
"$vm" ssh 'sudo apt-get update -qq && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends python3-jsonschema >/dev/null'
for target in /opt/openwaf /opt/openwaf-release; do
    tar -C "$root" --exclude=__pycache__ -cf - compose.yaml deploy tools ops policies schemas tests/appliance/composition \
        | "$vm" ssh "sudo mkdir -p $target && sudo tar -C $target -xf -"
done
# The installer must supply the maintenance code itself.
"$vm" ssh 'sudo rm -rf /opt/openwaf/tools/maintenance'
tar -C "$here" -cf - peers.sh guest.py proof.py activation_proof.py maintenance_proof.py compose.yaml standin.py \
    | "$vm" ssh 'sudo mkdir -p /opt/openwaf-test && sudo tar -C /opt/openwaf-test -xf -'
tar -C "$root/tests/protection/rig" -cf - origin.py | "$vm" ssh 'sudo tar -C /opt/openwaf-test -xf -'
tar -C "$work" -cf - material | "$vm" ssh 'sudo tar -C /opt/openwaf-test -xf -'
"$vm" ssh 'sudo tee /opt/openwaf-test/trivy.tar.gz >/dev/null' < "$archive"
tar -C "$cache" -cf - db java-db | "$vm" ssh 'sudo mkdir -p /var/lib/openwaf/maintenance/trivy && sudo tar -C /var/lib/openwaf/maintenance/trivy --no-same-owner -xf -'

step() {  # script, phase
    "$vm" ssh sudo python3 "/opt/openwaf-test/$1.py" "$2" > "$out/$1-$2.log"
    grep '^RESULTS ' "$out/$1-$2.log" | sed 's/^RESULTS //' > "$out/$1-$2.json"
}
step activation_proof install
"$vm" reboot
step maintenance_proof install
step activation_proof admit    # images pulled, gateway admitted: the first release signal
step maintenance_proof jobs
# A second release, with the jobs in a settled state.
step maintenance_proof release
step activation_proof cases
step maintenance_proof released
step maintenance_proof stopped

# The independent monitor, outside the appliance, on the report it last produced.
grep '^COVERAGE ' "$out/maintenance_proof-stopped.log" | sed 's/^COVERAGE //' > "$out/scan-coverage-stopped.json"
python3 -I - "$out" "$root" <<'PY'
import json, subprocess, sys
from datetime import datetime, timedelta
from pathlib import Path
out, root = Path(sys.argv[1]), Path(sys.argv[2])
pulled = json.loads((out / "scan-coverage-stopped.json").read_text())
(out / "monitor-config.json").write_text(json.dumps(pulled["config"]))
(out / "scan-coverage.json").write_text(json.dumps(pulled["report"], indent=2))
assets = [a["assetId"] for a in pulled["config"]["assets"]]
def monitor(now):
    done = subprocess.run([sys.executable, str(root / "tools/maintenance/assessment/assess.py"), "overdue",
                           str(out / "monitor-config.json"), str(out / "scan-coverage.json"), "--now", now],
                          capture_output=True, text=True)
    return done.returncode, json.loads(done.stdout)["overdue"]
assessed = datetime.strptime(pulled["report"]["assessedAt"], "%Y-%m-%dT%H:%M:%SZ")
rows = []
for check, now, expected in (
        ("monitor: nothing overdue while current", (assessed + timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ"), (0, [])),
        ("monitor: stopped timer flags every asset overdue", pulled["now"], (1, assets))):
    found = monitor(now)
    rows.append({"case": "T030", "check": check, "expected": str(expected), "observed": str(found),
                 "passed": found == expected})
(out / "monitor.json").write_text(json.dumps(rows))
PY
step maintenance_proof restarted
step maintenance_proof scheduled

python3 -I - "$out" <<'PY'
import json, sys
from pathlib import Path
names = ["activation_proof-install", "maintenance_proof-install", "activation_proof-admit", "maintenance_proof-jobs",
         "maintenance_proof-release", "activation_proof-cases", "maintenance_proof-released",
         "maintenance_proof-stopped", "monitor", "maintenance_proof-restarted", "maintenance_proof-scheduled"]
rows = [r for n in names for r in json.loads((Path(sys.argv[1]) / f"{n}.json").read_text())]
for row in rows:
    print(("PASS" if row["passed"] else "FAIL"), row["case"], row["check"],
          "" if row["passed"] and not row["check"].startswith("observed") else row["observed"])
failed = sum(not r["passed"] for r in rows)
print(f"{len(rows) - failed} passed, {failed} failed; evidence in {sys.argv[1]}")
sys.exit(1 if failed or not rows else 0)
PY
