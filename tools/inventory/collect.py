#!/usr/bin/env python3
"""Host-side, read-only collector of installed packages, kernel and running images.

    collect.py --site ID --asset ID

Standard library only, so it runs on the appliance host. It never runs inside
an application container. A source that cannot be read is reported as failed
with no items, never as empty.
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone


def output(*command):
    return subprocess.run(command, capture_output=True, text=True, timeout=120, check=True).stdout


def dpkg():
    lines = output("dpkg-query", "-W", "-f", "${db:Status-Status}\t${binary:Package}\t${Version}\n")
    return [{"component": name, "kind": "package", "version": version}
            for status, name, version in (line.split("\t") for line in lines.splitlines())
            if status == "installed"]


def kernel():
    return [{"component": "linux", "kind": "kernel", "version": output("uname", "-r").strip()}]


def images():
    """Images of running Compose services, identified by registry digest."""
    items = []
    for container in output("docker", "ps", "-q").split():
        info = json.loads(output("docker", "inspect", container))[0]
        image = json.loads(output("docker", "image", "inspect", info["Image"]))[0]
        labels = image["Config"].get("Labels") or {}
        digests = [d.split("@")[1] for d in image.get("RepoDigests") or []]
        item = {"component": info["Config"]["Labels"].get("com.docker.compose.service", info["Name"].strip("/")),
                "kind": "image", "version": labels.get("org.opencontainers.image.version", "unknown")}
        if digests:
            item["digest"] = digests[0]
        items.append(item)
    return items


def collect(site, asset):
    sources = {}
    for source in (dpkg, kernel, images):
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            sources[source.__name__] = {"status": "ok", "observedAt": stamp, "items": source()}
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError) as error:
            sources[source.__name__] = {"status": "failed", "observedAt": stamp, "items": [],
                                        "error": type(error).__name__}
    return {"site": site, "assetId": asset, "sources": sources}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--site", required=True)
    parser.add_argument("--asset", required=True)
    args = parser.parse_args(argv)
    result = collect(args.site, args.asset)
    print(json.dumps(result, indent=2))
    return 0 if all(s["status"] == "ok" for s in result["sources"].values()) else 1


if __name__ == "__main__":
    sys.exit(main())
