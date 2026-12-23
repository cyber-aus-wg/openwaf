#!/usr/bin/env python3
"""Render the approved path matrix into iptables and ip6tables rules (FR-001-05).

    render.py network.json        prints both rule sets

Only OpenWAF's own chains are declared, for `iptables-restore --noflush`, so
Docker's chains are never flushed. Host input, forwarded container traffic and
host output are filtered separately. The admission chain OPENWAF-ADMIT is
rendered empty: published traffic is dropped until activation opens it.
"""
import ipaddress
import json
import re
import sys

INTERFACE = re.compile(r"[a-z][a-z0-9_.-]{0,14}")
KEYS = {"publicInterface", "managementInterface", "bridgePrefix", "families", "redirectPort80",
        "approvedRevision"}
CHAINS = ("OPENWAF-INPUT", "OPENWAF-FORWARD", "OPENWAF-OUTPUT", "OPENWAF-ADMIT")
ESTABLISHED = "-m conntrack --ctstate RELATED,ESTABLISHED"
NEIGHBOUR = (133, 134, 135, 136)


class Refused(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise Refused(reason)


def address(text, version):
    try:
        value = ipaddress.ip_address(text)
    except ValueError as error:
        raise Refused(str(error)) from None
    require(value.version == version and not value.is_unspecified and not value.is_multicast,
            f"{text} is not a usable IPv{version} address")
    return f"{value}/{value.max_prefixlen}"


def validate(config):
    require(set(config) == KEYS, f"configuration keys must be exactly {sorted(KEYS)}")
    for key in ("publicInterface", "managementInterface", "bridgePrefix"):
        require(INTERFACE.fullmatch(str(config[key])), f"invalid {key}")
    require(config["publicInterface"] != config["managementInterface"],
            "public and management interfaces must differ")
    require(set(config["families"]) == {"ipv4", "ipv6"}, "state each family, using null to disable it")
    require(any(config["families"].values()), "no family is enabled")
    for name, family in config["families"].items():
        if family is None:
            continue
        version = int(name[-1])
        service = address(family["serviceAddress"], version)
        management = address(family["managementAddress"], version)
        require(service != management, "service and management addresses must differ")
        require(family["adminSources"], "no administration source is declared")
        for source in family["adminSources"]:
            network = ipaddress.ip_network(source)
            require(network.version == version and network.prefixlen > 0, f"unbounded source {source}")
        for jump in family.get("jumpHosts", []):
            require(INTERFACE.fullmatch(str(jump["interface"])), "invalid jump host interface")
            address(jump["address"], version)
            network = ipaddress.ip_network(jump["source"])
            require(network.version == version and network.prefixlen > 0, f"unbounded source {jump['source']}")
        for item in family["origins"] + family["egress"]:
            address(item["address"], version)
            require(isinstance(item["port"], int) and 0 < item["port"] < 65536, "invalid port")
            require(item.get("protocol", "tcp") in ("tcp", "udp"), "invalid protocol")
            require(item.get("scope", "containers") in ("containers", "host"), "invalid scope")


def chains(config, name):
    version, family = int(name[-1]), config["families"][name]
    public, admin = config["publicInterface"], config["managementInterface"]
    bridges = config["bridgePrefix"] + "+"
    inbound, forward, outbound = ["-i lo -j ACCEPT"], [], ["-o lo -j ACCEPT"]
    if family:
        inbound.append(f"{ESTABLISHED} -j ACCEPT")
        outbound.append(f"{ESTABLISHED} -j ACCEPT")
        if version == 6:
            for kind in NEIGHBOUR:
                rule = f"-p ipv6-icmp -m icmp6 --icmpv6-type {kind} -j ACCEPT"
                inbound.append(rule)
                outbound.append(rule)
        # Replies only; new packets from outside always meet the rules below.
        forward += [f"-o {bridges} {ESTABLISHED} --ctdir REPLY -j ACCEPT",
                    f"-i {bridges} {ESTABLISHED} --ctdir REPLY -j ACCEPT",
                    f"-i {bridges} -o {bridges} -m physdev --physdev-is-bridged -j ACCEPT"]
        service = address(family["serviceAddress"], version).split("/")[0]
        management = address(family["managementAddress"], version)
        for port in (443, 80) if config["redirectPort80"] else (443,):
            forward.append(f"-i {public} -p tcp -m conntrack --ctorigdst {service} "
                           f"--ctorigdstport {port} -j OPENWAF-ADMIT")
        for source in family["adminSources"]:
            source = str(ipaddress.ip_network(source))
            forward.append(f"-s {source} -i {admin} -p tcp -m conntrack --ctorigdst "
                           f"{management.split('/')[0]} --ctorigdstport 443 -j ACCEPT")
        # Host administration: the declared jump hosts, else the management path.
        jumps = family.get("jumpHosts") or [
            {"interface": admin, "source": source, "address": family["managementAddress"]}
            for source in family["adminSources"]]
        for jump in jumps:
            inbound.append(f"-s {ipaddress.ip_network(jump['source'])} -d {address(jump['address'], version)} "
                           f"-i {jump['interface']} -p tcp -m tcp --dport 22 -j ACCEPT")
        for item in family["origins"] + family["egress"]:
            protocol, target = item.get("protocol", "tcp"), address(item["address"], version)
            port = f"-p {protocol} -m {protocol} --dport {item['port']} -j ACCEPT"
            if item.get("scope") == "host":
                outbound.append(f"-d {target} {port}")
            else:
                forward.append(f"-d {target} -i {bridges} {port}")
    return {"OPENWAF-INPUT": inbound + ["-j DROP"], "OPENWAF-FORWARD": forward + ["-j DROP"],
            "OPENWAF-OUTPUT": outbound + ["-j DROP"], "OPENWAF-ADMIT": []}


def render(config):
    try:
        validate(config)
    except (KeyError, TypeError, AttributeError) as error:
        raise Refused(f"incomplete configuration: {error!r}") from None
    result = {}
    for name in ("ipv4", "ipv6"):
        lines = ["*filter"] + [f":{chain} - [0:0]" for chain in CHAINS]
        lines += [f"-A {chain} {rule}" for chain, rules in chains(config, name).items() for rule in rules]
        result[name] = "\n".join(lines + ["COMMIT", ""])
    return result


if __name__ == "__main__":
    try:
        with open(sys.argv[1], encoding="utf-8") as handle:
            print("\n".join(f"# {k}\n{v}" for k, v in render(json.load(handle)).items()))
    except (IndexError, OSError, ValueError) as error:
        sys.exit(f"ERROR: {error}")
