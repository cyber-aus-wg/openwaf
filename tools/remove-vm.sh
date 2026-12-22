#!/usr/bin/env bash
# Remove the OpenWAF test VM. See docs/test-vm.md.
#
#   tools/remove-vm.sh          delete the VM, keep the downloaded Debian image
#   tools/remove-vm.sh --all    delete every test VM and the downloaded image
#
# Nothing in the repository is touched and no software is uninstalled.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
home="${REPLICA_HOME:-$HOME/.cache/openwaf/replica}"

if [[ "${1:-}" == "--all" ]]; then
    if [[ -d "$home" ]]; then
        for dir in "$home"/*/; do
            name="$(basename "$dir")"
            [[ "$name" == "images" || ! -d "$dir" ]] && continue
            REPLICA_NAME="$name" "$here/replica.sh" destroy
        done
        rm -rf "$home"
    fi
    echo "All test VMs and the downloaded image are removed."
elif [[ $# -gt 0 ]]; then
    sed -n '2,/^set -euo/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'
    exit 2
else
    "$here/replica.sh" destroy
    echo "To also remove the downloaded image (about 450 MB): tools/remove-vm.sh --all"
fi

cat <<'EOF'
The virtual machine software is still installed. To remove that too:
  sudo apt remove qemu-system-x86 qemu-utils cloud-image-utils genisoimage
EOF
