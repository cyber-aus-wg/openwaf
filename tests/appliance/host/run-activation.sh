#!/usr/bin/env bash
# HOST-04 on a dedicated test VM (snapshot "base"). Needs OpenSSL here.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../../.." && pwd)"
export REPLICA_NAME="${REPLICA_NAME:-a001}"
vm="$root/tools/replica.sh"
out="${1:-$root/evidence/fixture-a/001-activation-$(date -u +%Y%m%dT%H%M%SZ)}"
mkdir -p "$out"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
python3 "$here/activation_material.py" "$work/material"

"$vm" reset base
"$vm" ssh 'sudo apt-get update -qq && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends python3-jsonschema >/dev/null'
tar -C "$root" --exclude=__pycache__ -cf - compose.yaml deploy tools policies schemas tests/appliance/composition \
    | "$vm" ssh 'sudo mkdir -p /opt/openwaf && sudo tar -C /opt/openwaf -xf -'
{ tar -C "$here" -cf - peers.sh guest.py proof.py activation_proof.py compose.yaml standin.py; } \
    | "$vm" ssh 'sudo mkdir -p /opt/openwaf-test && sudo tar -C /opt/openwaf-test -xf -'
tar -C "$root/tests/protection/rig" -cf - origin.py | "$vm" ssh 'sudo tar -C /opt/openwaf-test -xf -'
tar -C "$work" -cf - material | "$vm" ssh 'sudo tar -C /opt/openwaf-test -xf -'
step() {
    "$vm" ssh sudo python3 /opt/openwaf-test/activation_proof.py "$1" > "$out/$1.log"
    grep '^RESULTS ' "$out/$1.log" | sed 's/^RESULTS //' > "$out/$1.json"
}
step install
"$vm" reboot
step admit
step cases
step start-interrupted
"$vm" reboot
step after-interrupt
python3 -I - "$out" <<'PY'
import json, sys
from pathlib import Path
rows = [r for name in ("install", "admit", "cases", "start-interrupted", "after-interrupt")
        for r in json.loads((Path(sys.argv[1]) / f"{name}.json").read_text())]
for row in rows:
    print(("PASS" if row["passed"] else "FAIL"), row["case"], row["check"], "" if row["passed"] and not row["check"].endswith("observed") else row["observed"])
failed = sum(not r["passed"] for r in rows)
print(f"{len(rows) - failed} passed, {failed} failed; evidence in {sys.argv[1]}")
sys.exit(1 if failed or not rows else 0)
PY
