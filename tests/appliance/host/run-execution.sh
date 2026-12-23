#!/usr/bin/env bash
# Run the US3 execution-policy tests on a dedicated test VM (snapshot "base").
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$here/../../.."
export REPLICA_NAME="${REPLICA_NAME:-a001}"
vm="$root/tools/replica.sh"
out="${1:-$root/evidence/fixture-a/001-us3-$(date -u +%Y%m%dT%H%M%SZ)}"
mkdir -p "$out"

"$vm" reset base
"$vm" ssh 'sudo apt-get update -qq && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends fapolicyd auditd >/dev/null'
tar -C "$root" -cf - deploy/appliance deploy/debian | "$vm" ssh 'sudo mkdir -p /opt/openwaf && sudo tar -C /opt/openwaf -xf -'
tar -C "$here" -cf - execution.py | "$vm" ssh 'sudo mkdir -p /opt/openwaf-test && sudo tar -C /opt/openwaf-test -xf -'
step() {
    "$vm" ssh sudo python3 -I /opt/openwaf-test/execution.py "$1" > "$out/$1.log"
    grep '^RESULTS ' "$out/$1.log" | sed 's/^RESULTS //' > "$out/$1.json"
}
step prepare
"$vm" reboot
step observe
python3 -I - "$out" <<'PY'
import json, sys
from pathlib import Path
rows = [r for name in ("prepare", "observe")
        for r in json.loads((Path(sys.argv[1]) / f"{name}.json").read_text())]
for row in rows:
    print(("PASS" if row["passed"] else "FAIL"), row["case"], row["check"], "" if row["passed"] else row["observed"])
failed = sum(not r["passed"] for r in rows)
print(f"{len(rows) - failed} passed, {failed} failed; evidence in {sys.argv[1]}")
sys.exit(1 if failed or not rows else 0)
PY
