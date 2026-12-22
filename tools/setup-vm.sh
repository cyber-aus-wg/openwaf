#!/usr/bin/env bash
# Set up the OpenWAF test VM: a throwaway Debian 13 virtual machine for
# developers. One command, safe to run again. See docs/test-vm.md.
#
#   tools/setup-vm.sh          ask before each step that needs sudo
#   tools/setup-vm.sh --yes    do not ask
#
# It installs the virtual machine software if it is missing, gives your user
# fast (hardware-accelerated) virtual machines, then creates and starts the VM.
# It never changes anything inside the repository.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
PACKAGES="qemu-system-x86 qemu-utils cloud-image-utils genisoimage openssh-client curl"
ASSUME_YES=0
[[ "${1:-}" == "--yes" || "${1:-}" == "-y" ]] && ASSUME_YES=1

confirm() {
    (( ASSUME_YES )) && return 0
    local answer
    read -r -p "$1 [y/N] " answer || return 1
    [[ "$answer" =~ ^[Yy] ]]
}

echo "Step 1 of 3: virtual machine software"
if "$here/replica.sh" check >/dev/null 2>&1; then
    echo "  Already installed."
elif command -v apt-get >/dev/null 2>&1; then
    echo "  Needs: $PACKAGES"
    if confirm "  Install with sudo apt-get now?"; then
        sudo apt-get update -qq
        sudo apt-get install -y --no-install-recommends $PACKAGES
    else
        echo "  Skipped. Install them yourself, then run this script again."
        exit 1
    fi
else
    echo "  This machine does not use apt. Install the equivalent of:"
    echo "    $PACKAGES"
    echo "  then run this script again."
    exit 1
fi

echo "Step 2 of 3: fast virtual machines"
if [[ -w /dev/kvm ]] || id -nG "$(id -un)" | tr ' ' '\n' | grep -qx kvm; then
    echo "  Already enabled."
elif [[ ! -e /dev/kvm ]]; then
    echo "  This machine has no hardware acceleration. The VM will work, slowly."
elif confirm "  Add your user to the 'kvm' group with sudo? (Otherwise the VM works, slowly.)"; then
    sudo usermod -aG kvm "$(id -un)"
    echo "  Done. It applies to this script now and to new sign-ins afterwards."
else
    echo "  Skipped. The VM will work, slowly."
fi

echo "Step 3 of 3: create and start the VM"
"$here/replica.sh" up

cat <<'EOF'

The test VM is ready.

  tools/replica.sh ssh       open a shell inside it
  tools/replica.sh reset     put it back to a freshly installed machine
  tools/replica.sh stop      stop it for the day
  tools/remove-vm.sh         delete it

More: docs/test-vm.md
EOF
