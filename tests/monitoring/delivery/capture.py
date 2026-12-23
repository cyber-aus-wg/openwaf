"""Record every destination a network namespace sends to. Standard library only.

Runs in the namespace of the service under observation and needs NET_RAW.
Writes one line per new destination: protocol, name or address, port.
"""
import socket
import sys

OUTGOING = 4


def question(payload):
    labels, index = [], 12
    while index < len(payload) and payload[index]:
        labels.append(payload[index + 1:index + 1 + payload[index]].decode("ascii", "replace"))
        index += 1 + payload[index]
    return ".".join(labels).lower()


def destination(protocol, data):
    if protocol == 0x0806 and data[6:8] == b"\x00\x01":
        return ("arp", socket.inet_ntoa(data[24:28]), 0)
    if protocol == 0x86DD:
        address = socket.inet_ntop(socket.AF_INET6, data[24:40])
        return None if address.startswith(("ff", "fe80")) or address == "::1" else ("ipv6", address, data[6])
    if protocol != 0x0800:
        return None
    kind, address, header = data[9], socket.inet_ntoa(data[16:20]), (data[0] & 15) * 4
    segment = data[header:]
    port = int.from_bytes(segment[2:4])
    if address == "127.0.0.11" and kind == 17:  # the container resolver; its port is rewritten
        return ("dns", question(segment[8:]), 53)
    if address.startswith("127.") or address.startswith("224."):
        return None
    if kind == 6:
        return ("tcp", address, port) if segment[13] & 0x12 == 0x02 else None  # a new connection
    return ("udp", address, port) if kind == 17 else (f"ip-{kind}", address, 0)


def main(path):
    packets = socket.socket(socket.AF_PACKET, socket.SOCK_DGRAM, socket.htons(3))
    seen = set()
    with open(path, "a", buffering=1) as out:
        print("ready", file=out)
        while True:
            data, (_, protocol, kind, *_) = packets.recvfrom(65535)
            found = destination(protocol, data) if kind == OUTGOING else None
            if found and found not in seen:
                seen.add(found)
                print(*found, file=out)


if __name__ == "__main__":
    main(sys.argv[1])
