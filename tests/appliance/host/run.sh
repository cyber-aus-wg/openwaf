#!/usr/bin/env bash
# Run the US2 host tests on a dedicated test VM. See ../README.md.
# Needs the VM snapshot "base": a Debian 13 VM with docker.io, docker-cli,
# docker-compose, iptables, curl and the pinned python image.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$here/../../.."
export REPLICA_NAME="${REPLICA_NAME:-a001}"
vm="$root/tools/replica.sh"
out="${1:-$root/evidence/fixture-a/001-us2-$(date -u +%Y%m%dT%H%M%SZ)}"
mkdir -p "$out"

"$vm" reset base
tar -C "$root" -cf - deploy/appliance deploy/debian | "$vm" ssh 'sudo mkdir -p /opt/openwaf && sudo tar -C /opt/openwaf -xf -'
tar -C "$here" -cf - compose.yaml standin.py peers.sh guest.py | "$vm" ssh 'sudo mkdir -p /opt/openwaf-test && sudo tar -C /opt/openwaf-test -xf -'
step() {
    "$vm" ssh sudo python3 -I /opt/openwaf-test/guest.py "$1" | tee "$out/$1.log" | grep -v '^RESULTS ' || true
    grep '^RESULTS ' "$out/$1.log" | sed 's/^RESULTS //' > "$out/$1.json"
}
step setup
"$vm" reboot
step paths
"$vm" reboot
step after-boot-unready
step cut-egress
"$vm" reboot
step after-boot-ready
python3 -I - "$out" <<'PY'
import json, sys
from pathlib import Path
rows = [r for name in ("paths", "after-boot-unready", "after-boot-ready")
        for r in json.loads((Path(sys.argv[1]) / f"{name}.json").read_text())]
for row in rows:
    print(("PASS" if row["passed"] else "FAIL"), row["case"], row["check"], "" if row["passed"] else row["observed"])
failed = sum(not r["passed"] for r in rows)
print(f"{len(rows) - failed} passed, {failed} failed; evidence in {sys.argv[1]}")
sys.exit(1 if failed or not rows else 0)
PY
