#!/bin/sh
# Test peers on the VM: separate network namespaces stand in for the client,
# administration and origin machines, each behind its own interface.
set -eu
peer() {  # namespace, host interface, host cidr, peer cidr
    ip netns add "$1"
    ip link add "$2" type veth peer name eth0 netns "$1"
    ip addr add "$3" dev "$2"
    ip link set "$2" up
    ip -n "$1" addr add "$4" dev eth0
    ip -n "$1" link set lo up
    ip -n "$1" link set eth0 up
    ip -n "$1" route add default via "${3%/*}"
}
peer client wan0 192.0.2.10/24 192.0.2.50/24
peer admin mgmt0 198.51.100.10/24 198.51.100.20/24
peer origin origin0 203.0.113.1/24 203.0.113.30/24
ip -n admin addr add 198.51.100.66/24 dev eth0
ip addr add fd00:2::10/64 dev wan0 nodad
ip -n client addr add fd00:2::50/64 dev eth0 nodad
for port in 8443 9999; do
    ip netns exec origin setsid python3 -I -m http.server "$port" --bind 203.0.113.30 \
        --directory /opt/openwaf-test/origin >/dev/null 2>&1 &
done
