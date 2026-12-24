#!/usr/bin/env python3
"""Judge a rendered Compose candidate before it is deployed (FR-001-02, FR-001-04).

    docker compose config --format json > candidate.json
    compose_policy.py candidate.json approved-ports.json

approved-ports.json is a list of [host address, published port, protocol].
Exit 0 accepted, 1 rejected, 2 the check could not run. This judges the
declaration only; effective listeners and forwarding are observed separately.
"""
import json
import posixpath
import re
import sys

SITE_ROOT = "/srv/openwaf/"
# The activation volume of FR-001-09: only the setup API, as its reserved user.
ACTIVATION = "/srv/openwaf/activation"
SETUP_API, SETUP_UID = "setup-api", "8060"
# Flow F2: the one internal port the management proxy calls. It is exposed on an internal network, never published.
SETUP_EXPOSE = ["8060"]
ACTIVATION_MOUNTS = {f"{ACTIVATION}/requests": False, f"{ACTIVATION}/candidates": False,
                     f"{ACTIVATION}/results": True}  # folder: must be read-only
SECRET_NAME = re.compile("PASSWORD|SECRET|TOKEN|PRIVATE_KEY", re.IGNORECASE)


def reaches_activation(service):
    """True when a volume of the service is, or lies under, the activation folder (bind or named)."""
    for volume in service.get("volumes", []):
        if volume.get("type") == "bind":
            if (posixpath.normpath(volume["source"]) + "/").startswith(ACTIVATION + "/"):
                return True
        elif "activation" in str(volume.get("source", "")) or str(volume.get("target", "")).startswith(ACTIVATION):
            return True
    return False


def mounts(name, service):
    for volume in service.get("volumes", []):
        if volume.get("type") != "bind":
            # A named volume cannot stand in for the activation folders, so it is judged by its name and target.
            if reaches_activation({"volumes": [volume]}):
                yield "ACTIVATION_VOLUME", str(volume.get("source") or volume.get("target"))
            continue
        source = posixpath.normpath(volume["source"])
        if source in ("/run", "/var/run") or re.search(r"(docker|containerd|podman)[^/]*\.sock|/run/docker", source):
            yield "RUNTIME_SOCKET", source
        elif not source.startswith(SITE_ROOT):
            yield "HOST_MOUNT", source
        elif (source + "/").startswith(ACTIVATION + "/"):
            required = ACTIVATION_MOUNTS.get(source)
            if name != SETUP_API or required is None or (required and not volume.get("read_only")):
                yield "ACTIVATION_VOLUME", source
        elif not volume.get("read_only"):
            yield "WRITABLE_MOUNT", source


def service_findings(name, service, approved):
    yield from mounts(name, service)
    if service.get("privileged") or service.get("cap_add") or service.get("devices"):
        yield "PRIVILEGED", "privileged, added capability or device"
    for key in ("network_mode", "pid", "ipc", "userns_mode"):
        if service.get(key) == "host":
            yield "HOST_NAMESPACE", key
    user = str(service.get("user") or "")
    if user.split(":")[0] in ("", "0", "root"):
        yield "ROOT_USER", user or "no user declared"
    if (user.split(":")[0] == SETUP_UID) != (name == SETUP_API):
        yield "ACTIVATION_IDENTITY", f"user {SETUP_UID} belongs to {SETUP_API} only"
    if "ALL" not in service.get("cap_drop", []):
        yield "CAPABILITIES", "cap_drop must include ALL"
    if "no-new-privileges:true" not in service.get("security_opt", []):
        yield "NEW_PRIVILEGES", "no-new-privileges is not set"
    if not service.get("read_only"):
        yield "WRITABLE_ROOT", "root filesystem is writable"
    limits = service.get("deploy", {}).get("resources", {}).get("limits", {})
    if not (limits.get("memory") and limits.get("cpus")):
        yield "NO_LIMITS", "memory and cpu limits are required"
    if not re.search(r"@sha256:[0-9a-f]{64}$", service.get("image", "")):
        yield "MUTABLE_IMAGE", service.get("image", "no image")
    exposed = [str(port) for port in service.get("expose") or []]
    allowed = SETUP_EXPOSE if name == SETUP_API else []
    if reaches_activation(service) and (service.get("ports") or exposed not in ([], allowed)):
        yield "ACTIVATION_LISTENER", "only the setup API may expose its internal port; nothing is published"
    for port in service.get("ports", []):
        binding = (port.get("host_ip", "0.0.0.0"), str(port.get("published", "")), port.get("protocol", "tcp"))
        if binding not in approved:
            yield "UNAPPROVED_PORT", ":".join(binding)
    for name, value in (service.get("environment") or {}).items():
        if SECRET_NAME.search(name) and not name.endswith("_FILE") and value:
            yield "LITERAL_SECRET", name


def check(candidate, approved):
    services = candidate.get("services") or {}
    if not services:
        return ["-:NO_SERVICES: nothing to judge"]
    return [f"{name}:{code}: {detail}" for name, service in sorted(services.items())
            for code, detail in service_findings(name, service, approved)]


def main(argv):
    try:
        candidate_path, approved_path = argv
        with open(candidate_path, encoding="utf-8") as handle:
            candidate = json.load(handle)
        with open(approved_path, encoding="utf-8") as handle:
            approved = {(a, str(p), proto) for a, p, proto in json.load(handle)}
        findings = check(candidate, approved)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print("\n".join(findings) or "accepted")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
