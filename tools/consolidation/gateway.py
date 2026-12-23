"""Gateway runtime qualification for FR-009-05 and CON-05.

qualify() checks an observed runtime against a policy supplied by the caller. The
policy is an input, not an approval: the approved Alpine release, platforms and
digest are not decided, so nothing here names one. PROBE_SCRIPT runs inside a
throwaway container started with --network none and --pull never. Its output is
parsed by parse_probe(). The record returned by qualify() keeps the observed
version and module identity whatever the verdict.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time

PROBE_SCRIPT = r"""
echo '@@os-release'; cat /etc/os-release 2>&1
echo '@@arch'; uname -m
echo '@@nginx'; nginx -v 2>&1
echo '@@crs'; grep -rhoE 'crs_setup_version=[0-9]+' /opt/owasp-crs 2>/dev/null | sort -u | head -n 1
echo '@@libc'; ldd --version 2>&1 | head -n 2
echo '@@modules'; sha256sum /usr/lib/nginx/modules/ngx_http_modsecurity_module.so 2>&1
echo '@@libmodsecurity'; lib=$(ldd /usr/lib/nginx/modules/ngx_http_modsecurity_module.so 2>&1 | grep -o '/[^ ]*libmodsecurity[^ ]*' | head -n 1); readlink -f "$lib"; sha256sum "$(readlink -f "$lib")" 2>&1
"""


def observe_image(image_ref, docker="docker"):
    """Run the probe in a throwaway container with no network and no pull."""
    name = f"openwaf-009-gw-probe-{os.getpid()}-{int(time.time())}"
    command = [
        docker, "run", "--rm", "--pull", "never", "--network", "none", "--name", name,
        "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges:true",
        "--entrypoint", "sh", image_ref, "-c", PROBE_SCRIPT,
    ]
    completed = subprocess.run(command, capture_output=True, text=True, check=False, timeout=120)
    return completed.stdout


_ARCH = {"x86_64": "amd64", "aarch64": "arm64"}
_DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")


def parse_probe(text):
    """Turn PROBE_SCRIPT output into an observed runtime description."""
    sections = {}
    current = None
    for line in text.splitlines():
        if line.startswith("@@"):
            current = line[2:].strip()
            sections[current] = []
        elif current is not None:
            sections[current].append(line)

    def body(name):
        return "\n".join(sections.get(name, []))

    release = {}
    for line in sections.get("os-release", []):
        if "=" in line:
            key, value = line.split("=", 1)
            release[key] = value.strip().strip('"')
    arch = body("arch").strip()
    nginx = re.search(r"nginx/(\d[\w.]*)", body("nginx"))
    crs_raw = re.search(r"crs_setup_version=(\d+)", body("crs"))
    crs = None
    if crs_raw and len(crs_raw.group(1)) in (4, 5):
        digits = crs_raw.group(1)
        crs = f"{digits[0]}.{int(digits[1:3])}.{int(digits[3:])}"
    libc_text = body("libc").lower()
    libc = "glibc" if ("glibc" in libc_text or "gnu libc" in libc_text) else (
        "musl" if "musl" in libc_text else None)
    modules = {}
    for line in sections.get("modules", []):
        match = re.match(r"^([0-9a-f]{64})\s+(\S+)$", line.strip())
        if match:
            modules[os.path.basename(match.group(2))] = "sha256:" + match.group(1)
    lib_lines = [line.strip() for line in sections.get("libmodsecurity", []) if line.strip()]
    lib_version = None
    if lib_lines:
        found = re.search(r"libmodsecurity\.so\.(\d+\.\d+\.\d+)", lib_lines[0])
        lib_version = found.group(1) if found else None
    return {
        "os": {"id": release.get("ID"), "versionId": release.get("VERSION_ID"),
               "prettyName": release.get("PRETTY_NAME")},
        "platform": f"linux/{_ARCH.get(arch, arch)}" if arch else None,
        "nginx": nginx.group(1) if nginx else None,
        "crs": crs,
        "libc": libc,
        "libmodsecurity": lib_version,
        "modules": modules,
    }


def qualify(observed, policy):
    """Return verdict, findings and the record of what was observed."""
    findings = []
    os_info = observed.get("os") or {}
    if "alpineReleases" in policy:
        if os_info.get("id") != "alpine":
            findings.append(f"os: {os_info.get('id')} {os_info.get('versionId')} is not Alpine")
        elif os_info.get("versionId") not in policy["alpineReleases"]:
            findings.append(f"os: Alpine {os_info.get('versionId')} is not an approved release")
    if observed.get("platform") not in policy.get("platforms", []):
        findings.append(f"platform: {observed.get('platform')} is not an approved platform")
    if policy.get("libc") and observed.get("libc") != policy["libc"]:
        findings.append(f"libc: {observed.get('libc')} where {policy['libc']} is required")
    branch = policy.get("crsBranch")
    crs = observed.get("crs")
    if branch and not (crs and re.match(rf"^{re.escape(branch)}\.\d+$", crs)):
        findings.append(f"crs: {crs} is not in the approved CRS {branch}.x branch")
    major = policy.get("libmodsecurityMajor")
    lib_version = observed.get("libmodsecurity")
    if major and not (lib_version and lib_version.split(".")[0] == major):
        findings.append(f"libmodsecurity: {lib_version} is not major {major}")
    modules = observed.get("modules") or {}
    for name in policy.get("requiredModules", []):
        if not _DIGEST.match(modules.get(name) or ""):
            findings.append(f"module: {name} is missing or has no sha256 identity")
    record = {
        "observed": {key: observed.get(key) for key in
                     ("os", "platform", "nginx", "crs", "libc", "libmodsecurity")},
        "moduleIdentity": dict(modules),
    }
    return {"verdict": "Failed" if findings else "Passed", "findings": findings, "record": record}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Qualify a gateway image against a policy file.")
    parser.add_argument("--image", required=True)
    parser.add_argument("--policy", required=True, help="JSON policy supplied by the approver")
    parser.add_argument("--docker", default="docker")
    args = parser.parse_args(argv)
    policy = json.loads(open(args.policy, encoding="utf-8").read())
    observed = parse_probe(observe_image(args.image, docker=args.docker))
    result = qualify(observed, policy)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["verdict"] == "Passed" else 1


if __name__ == "__main__":
    sys.exit(main())
