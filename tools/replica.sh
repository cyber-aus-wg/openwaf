#!/usr/bin/env bash
# A disposable Debian 13 virtual machine for host-level tests.
#
# Use it for anything that needs a real kernel, firewall or boot: execution
# policy, auditd, host and forwarded packet paths, reboot behaviour and
# clean-host restore. See docs/test-vm.md. To get started: tools/setup-vm.sh
#
#   tools/replica.sh up                 create (first time) or start the replica
#   tools/replica.sh ssh [command...]   open a shell, or run one command
#   tools/replica.sh copy SRC... DEST   copy files in; DEST is a path in the replica
#   tools/replica.sh reboot             really reboot it and wait until it is back
#   tools/replica.sh snapshot [name]    save the current state (default: checkpoint)
#   tools/replica.sh reset [name]       return to a snapshot (default: clean)
#   tools/replica.sh stop               shut it down, keep the disk
#   tools/replica.sh destroy            delete the replica and its snapshots
#   tools/replica.sh status             show state, ports and snapshots
#   tools/replica.sh check              check this machine can run it
#
# Settings (environment variables, all optional):
#   REPLICA_NAME      which replica; use one per worktree       (default: default)
#   REPLICA_SSH_PORT  loopback port for SSH                      (default: 2222)
#   REPLICA_FORWARDS  extra loopback forwards, host:guest pairs  (example: 8443:443,8444:8443)
#   REPLICA_CPUS      virtual CPUs                               (default: 2)
#   REPLICA_MEMORY    memory in MiB                              (default: 2048)
#   REPLICA_DISK      disk size                                  (default: 20G)
#   REPLICA_HOME      where replicas are kept                    (default: ~/.cache/openwaf/replica)
#
# CPUs, memory, disk and ports are fixed when a replica is created. To change
# them, destroy it and run `up` again.
set -euo pipefail

# Pinned Debian 13 (trixie) cloud image. Change build and checksum together,
# from SHA512SUMS in the same upstream folder.
IMAGE_BUILD="20261217-2695"
IMAGE_FILE="debian-13-generic-amd64-${IMAGE_BUILD}.qcow2"
IMAGE_URL="https://cloud.debian.org/images/cloud/trixie/${IMAGE_BUILD}/${IMAGE_FILE}"
IMAGE_SHA512="9f1a8c1fbca490070086a4c815400a9e6da6815aabe14cc855f295177feb51b4d24eb88beeafcd8979231f7b0571b03cea264aa4a1c4eb8e18fcbcf8fb953c96"

NAME="${REPLICA_NAME:-default}"
HOME_DIR="${REPLICA_HOME:-$HOME/.cache/openwaf/replica}"
DIR="$HOME_DIR/$NAME"
BASE="$HOME_DIR/images/$IMAGE_FILE"
DISK="$DIR/disk.qcow2"
KEY="$DIR/id_ed25519"
PIDFILE="$DIR/qemu.pid"
SETTINGS="$DIR/settings"
GUEST_USER="openwaf"
PACKAGES="qemu-system-x86 qemu-utils cloud-image-utils genisoimage openssh-client curl"

# If your user has been added to the kvm group but this session predates that,
# re-run under the group so the VM is fast without signing out first.
if [[ -e /dev/kvm && ! -w /dev/kvm && -z "${REPLICA_REEXEC:-}" ]] && command -v sg >/dev/null 2>&1 \
        && getent group kvm | cut -d: -f4 | tr ',' '\n' | grep -qx "$(id -un)"; then
    export REPLICA_REEXEC=1
    exec sg kvm -c "$(printf '%q ' "$0" "$@")"
fi

say()  { printf '%s\n' "$*"; }
fail() { printf 'replica: %s\n' "$*" >&2; exit 1; }

[[ "$NAME" =~ ^[a-z0-9][a-z0-9-]{0,30}$ ]] || fail "REPLICA_NAME must be lowercase letters, digits and hyphens"

load_settings() {
    if [[ -f "$SETTINGS" ]]; then
        # shellcheck disable=SC1090
        . "$SETTINGS"
    else
        SSH_PORT="${REPLICA_SSH_PORT:-2222}"
        FORWARDS="${REPLICA_FORWARDS:-}"
        CPUS="${REPLICA_CPUS:-2}"
        MEMORY="${REPLICA_MEMORY:-2048}"
        DISK_SIZE="${REPLICA_DISK:-20G}"
    fi
}

exists()  { [[ -f "$DISK" ]]; }
running() { [[ -f "$PIDFILE" ]] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; }

ssh_opts() {
    printf '%s\n' -i "$KEY" -p "$SSH_PORT" \
        -o UserKnownHostsFile="$DIR/known_hosts" -o StrictHostKeyChecking=accept-new \
        -o IdentitiesOnly=yes -o LogLevel=ERROR -o ConnectTimeout=5
}

guest() {
    local opts; mapfile -t opts < <(ssh_opts)
    ssh "${opts[@]}" "$GUEST_USER@127.0.0.1" "$@"
}

cmd_check() {
    local ok=0 tool
    if [[ "$(uname -s)" != "Linux" || "$(uname -m)" != "x86_64" ]]; then
        say "  platform   $(uname -sm) is not supported; a Linux x86_64 machine is needed"; ok=1
    fi
    for tool in qemu-system-x86_64 qemu-img cloud-localds ssh ssh-keygen curl sha512sum; do
        if command -v "$tool" >/dev/null 2>&1; then
            printf '  %-20s ok\n' "$tool"
        else
            printf '  %-20s MISSING\n' "$tool"; ok=1
        fi
    done
    if [[ -w /dev/kvm ]]; then
        say "  hardware acceleration ok"
    elif [[ -e /dev/kvm ]]; then
        say "  hardware acceleration NOT AVAILABLE to your user (the replica will work, slowly)"
        say "    To fix:  tools/setup-vm.sh"
    else
        say "  hardware acceleration NOT AVAILABLE on this machine (the replica will work, slowly)"
    fi
    if (( ok )); then
        say ""
        say "Install what is missing on Debian or Ubuntu with:"
        say "  sudo apt install $PACKAGES"
    fi
    return "$ok"
}

require_tools() {
    cmd_check >/dev/null 2>&1 || { cmd_check || true; fail "this machine is not ready; see above"; }
}

fetch_image() {
    [[ -f "$BASE" ]] && return 0
    mkdir -p "$(dirname "$BASE")"
    say "Downloading the Debian 13 image (about 450 MB, once per machine)..."
    curl -fL --retry 3 --progress-bar -o "$BASE.part" "$IMAGE_URL"
    if ! echo "$IMAGE_SHA512  $BASE.part" | sha512sum --check --quiet -; then
        rm -f "$BASE.part"
        fail "the downloaded image did not match its pinned checksum; nothing was kept"
    fi
    chmod 0444 "$BASE.part"
    mv "$BASE.part" "$BASE"
}

port_free() { ! (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null; }

create() {
    load_settings
    port_free "$SSH_PORT" || fail "port $SSH_PORT is in use; set REPLICA_SSH_PORT to another port"
    fetch_image
    mkdir -p "$DIR"; chmod 0700 "$DIR"
    cat > "$SETTINGS" <<EOF
SSH_PORT=$(printf '%q' "$SSH_PORT")
FORWARDS=$(printf '%q' "$FORWARDS")
CPUS=$(printf '%q' "$CPUS")
MEMORY=$(printf '%q' "$MEMORY")
DISK_SIZE=$(printf '%q' "$DISK_SIZE")
EOF
    ssh-keygen -q -t ed25519 -N '' -C "openwaf-replica-$NAME" -f "$KEY"
    cat > "$DIR/user-data" <<EOF
#cloud-config
hostname: openwaf-replica-$NAME
users:
  - name: $GUEST_USER
    gecos: Disposable test user
    shell: /bin/bash
    sudo: ALL=(ALL) NOPASSWD:ALL
    lock_passwd: true
    ssh_authorized_keys:
      - $(cat "$KEY.pub")
ssh_pwauth: false
EOF
    printf 'instance-id: openwaf-replica-%s\nlocal-hostname: openwaf-replica-%s\n' "$NAME" "$NAME" > "$DIR/meta-data"
    cloud-localds "$DIR/seed.img" "$DIR/user-data" "$DIR/meta-data"
    qemu-img create -q -f qcow2 -b "$BASE" -F qcow2 "$DISK" "$DISK_SIZE"
}

start() {
    load_settings
    running && return 0
    port_free "$SSH_PORT" || fail "port $SSH_PORT is in use by something else"
    local net="user,id=n0,hostfwd=tcp:127.0.0.1:${SSH_PORT}-:22" pair accel
    if [[ -n "$FORWARDS" ]]; then
        IFS=',' read -ra pairs <<< "$FORWARDS"
        for pair in "${pairs[@]}"; do
            [[ "$pair" =~ ^[0-9]+:[0-9]+$ ]] || fail "REPLICA_FORWARDS entries look like 8443:443"
            net+=",hostfwd=tcp:127.0.0.1:${pair%%:*}-:${pair##*:}"
        done
    fi
    if [[ -w /dev/kvm ]]; then
        accel=(-accel kvm -cpu host)
    else
        accel=(-accel tcg -cpu max)
        say "Running without hardware acceleration. Expect it to be slow. Run tools/setup-vm.sh to fix that."
    fi
    rm -f "$PIDFILE"
    qemu-system-x86_64 -name "openwaf-replica-$NAME" -machine q35 "${accel[@]}" \
        -smp "$CPUS" -m "$MEMORY" \
        -drive "file=$DISK,if=virtio,format=qcow2" \
        -drive "file=$DIR/seed.img,if=virtio,format=raw,readonly=on" \
        -netdev "$net" -device virtio-net-pci,netdev=n0 \
        -display none -serial "file:$DIR/console.log" \
        -pidfile "$PIDFILE" -daemonize
}

wait_ready() {
    local limit="${1:-600}" waited=0
    printf 'Waiting for the replica to be ready'
    until guest true 2>/dev/null; do
        running || { say ""; fail "the replica stopped while starting; see $DIR/console.log"; }
        (( waited >= limit )) && { say ""; fail "no SSH after ${limit}s; see $DIR/console.log"; }
        sleep 3; waited=$((waited + 3)); printf '.'
    done
    guest 'sudo cloud-init status --wait >/dev/null 2>&1 || true'
    say " ready."
}

stop() {
    running || return 0
    local pid waited=0; pid="$(cat "$PIDFILE")"
    guest 'sudo systemctl poweroff' >/dev/null 2>&1 || true
    while kill -0 "$pid" 2>/dev/null && (( waited < 90 )); do sleep 1; waited=$((waited + 1)); done
    if kill -0 "$pid" 2>/dev/null; then
        kill "$pid" 2>/dev/null || true
        sleep 1
    fi
    rm -f "$PIDFILE"
}

snapshots() { qemu-img snapshot -U -l "$DISK" 2>/dev/null | awk 'NR>2 {print $2}'; }
has_snapshot() { snapshots | grep -qxF "$1"; }
check_snapshot_name() { [[ "$1" =~ ^[A-Za-z0-9][A-Za-z0-9._-]{0,40}$ ]] || fail "snapshot names use letters, digits, dot, hyphen and underscore"; }

save_snapshot() {  # name; the replica must be stopped
    has_snapshot "$1" && qemu-img snapshot -d "$1" "$DISK"
    qemu-img snapshot -c "$1" "$DISK"
}

need_replica() { exists || fail "no replica named '$NAME' yet. Run: tools/replica.sh up"; load_settings; }
need_running() { need_replica; running || fail "the replica is stopped. Run: tools/replica.sh up"; }

cmd_up() {
    require_tools
    if ! exists; then
        say "Creating replica '$NAME'..."
        create
        start
        wait_ready 900
        say "Saving the 'clean' snapshot..."
        stop
        save_snapshot clean
    fi
    load_settings
    if running; then
        say "Replica '$NAME' is already running."
    else
        start
        wait_ready
    fi
    say "Replica '$NAME' is up. Open a shell with: tools/replica.sh ssh"
}

cmd_ssh() {
    need_running
    if (( $# )); then guest "$@"; else guest -t; fi
}

cmd_copy() {
    need_running
    (( $# >= 2 )) || fail "usage: tools/replica.sh copy SRC... DEST"
    local opts args=("$@") dest="${*: -1}"
    unset 'args[-1]'
    mapfile -t opts < <(ssh_opts)
    opts=("${opts[@]/#-p/-P}")
    scp -r "${opts[@]}" "${args[@]}" "$GUEST_USER@127.0.0.1:$dest"
}

cmd_reboot() {
    need_running
    local before; before="$(guest 'cat /proc/sys/kernel/random/boot_id')"
    guest 'sudo systemctl reboot' >/dev/null 2>&1 || true
    sleep 5
    wait_ready
    [[ "$(guest 'cat /proc/sys/kernel/random/boot_id')" != "$before" ]] || fail "the replica did not reboot"
    say "Rebooted. Kernel: $(guest 'uname -r')"
}

cmd_snapshot() {
    need_replica
    local name="${1:-checkpoint}" was_running=0
    check_snapshot_name "$name"
    [[ "$name" != "clean" ]] || fail "'clean' is the pristine snapshot; choose another name"
    running && was_running=1
    stop
    save_snapshot "$name"
    say "Saved snapshot '$name'."
    if (( was_running )); then start; wait_ready; fi
}

cmd_reset() {
    need_replica
    local name="${1:-clean}"
    check_snapshot_name "$name"
    has_snapshot "$name" || fail "no snapshot named '$name'. Available: $(snapshots | tr '\n' ' ')"
    stop
    qemu-img snapshot -a "$name" "$DISK"
    start
    wait_ready
    say "Replica '$NAME' is back at snapshot '$name'."
}

cmd_stop() {
    need_replica
    stop
    say "Replica '$NAME' is stopped. Its disk and snapshots are kept."
}

cmd_destroy() {
    exists || [[ -d "$DIR" ]] || { say "No replica named '$NAME'."; return 0; }
    load_settings
    stop
    rm -rf "$DIR"
    say "Replica '$NAME' is deleted. The downloaded image is kept for next time."
}

cmd_status() {
    if ! exists; then say "Replica '$NAME': not created. Run: tools/replica.sh up"; return 0; fi
    load_settings
    say "Replica '$NAME': $(running && echo running || echo stopped)"
    say "  image      Debian 13, build $IMAGE_BUILD"
    say "  size       $CPUS CPUs, $MEMORY MiB memory, $DISK_SIZE disk"
    say "  ssh        127.0.0.1:$SSH_PORT as $GUEST_USER (tools/replica.sh ssh)"
    [[ -n "$FORWARDS" ]] && say "  forwards   $FORWARDS (host:replica, loopback only)"
    say "  snapshots  $(snapshots | tr '\n' ' ')"
    say "  files      $DIR"
}

usage() { sed -n '2,/^set -euo/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'; }

command="${1:-help}"; shift || true
case "$command" in
    up)       cmd_up "$@" ;;
    ssh)      cmd_ssh "$@" ;;
    copy)     cmd_copy "$@" ;;
    reboot)   cmd_reboot "$@" ;;
    snapshot) cmd_snapshot "$@" ;;
    reset)    cmd_reset "$@" ;;
    stop)     cmd_stop "$@" ;;
    destroy)  cmd_destroy "$@" ;;
    status)   cmd_status "$@" ;;
    check)    cmd_check "$@" ;;
    help|-h|--help) usage ;;
    *) usage >&2; exit 2 ;;
esac
