#!/usr/bin/env bash
# T008 on a dedicated test VM (snapshot "base"): the installer, first proof and host adapter.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../../.." && pwd)"
export REPLICA_NAME="${REPLICA_NAME:-a001}"
vm="$root/tools/replica.sh"
out="${1:-$root/evidence/fixture-a/001-installer-$(date -u +%Y%m%dT%H%M%SZ)}"
mkdir -p "$out"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
python3 "$here/material.py" "$work/material"

"$vm" reset base
# The release source is copied beside the installed tree; the installer copies it to /opt/openwaf.
tar -C "$root" --exclude=__pycache__ -cf - compose.yaml deploy tools policies schemas tests/fixtures/activation-result \
    | "$vm" ssh 'sudo mkdir -p /opt/openwaf-src && sudo tar -C /opt/openwaf-src -xf -'
tar -C "$here" -cf - peers.sh guest.py proof.py installer_proof.py compose.yaml standin.py \
    | "$vm" ssh 'sudo mkdir -p /opt/openwaf-test && sudo tar -C /opt/openwaf-test -xf -'
tar -C "$root/tests/appliance/composition" -cf - synthetic.env \
    | "$vm" ssh 'sudo tar -C /opt/openwaf-test -xf -'
tar -C "$root/tests/protection/rig" -cf - origin.py | "$vm" ssh 'sudo tar -C /opt/openwaf-test -xf -'
tar -C "$work" -cf - material | "$vm" ssh 'sudo tar -C /opt/openwaf-test -xf -'
step() {
    "$vm" ssh sudo env OPENWAF_SOURCE=/opt/openwaf-src python3 /opt/openwaf-test/installer_proof.py "$1" > "$out/$1.log" 2>&1 || true
    grep '^RESULTS ' "$out/$1.log" | sed 's/^RESULTS //' > "$out/$1.json" || true
}
step setup
"$vm" reboot
step install
"$vm" reboot
step prove
"$vm" reboot
step after-boot
python3 -I - "$out" <<'PY'
import json, sys
from pathlib import Path
rows = [r for name in ("install", "prove", "after-boot")
        for r in json.loads((Path(sys.argv[1]) / f"{name}.json").read_text() or "[]")]
for row in rows:
    print(("PASS" if row["passed"] else "FAIL"), row["case"], row["check"], "" if row["passed"] else row["observed"])
failed = sum(not r["passed"] for r in rows)
print(f"{len(rows) - failed} passed, {failed} failed; evidence in {sys.argv[1]}")
sys.exit(1 if failed or not rows else 0)
PY
