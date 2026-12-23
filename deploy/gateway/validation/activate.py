#!/usr/bin/env python3
"""Validate a site and policy candidate and, only if it passes, activate it.

    activate.py --state DIR --site site.json --bundle DIR... --secrets DIR \\
                --public-key sign.pub [--compose -f compose.yaml ...]

Installation and updates use this same command and receive the same
policy-validation result. Exit 0 accepted, 1 rejected, 2 could not run.
A refused candidate leaves the active release untouched.

Each decided attempt appends one `event` record to STATE/observations.jsonl
(for 004), and each release states its image and rule bundle identities in
identity.json (for the 001 inventory and 005).
"""
import argparse
import contextlib
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
for folder in ("deploy/gateway/sites", "deploy/gateway/tls", "deploy/gateway/upstream", "deploy/gateway/validation",
               "tools"):
    sys.path.insert(0, str(ROOT / folder))

import bundle  # noqa: E402
import contracts  # noqa: E402
import material  # noqa: E402
import render  # noqa: E402
import stage  # noqa: E402

IMAGE, CRS_VERSION = stage.IMAGE, stage.CRS_VERSION   # one source: deploy/gateway/upstream/stage.py
UPSTREAM_IN_GATEWAY = render.UPSTREAM
NONE = "sha256:" + "0" * 64


def upstream_path():
    """The host folder of the staged Core Rule Set, mounted read-only at UPSTREAM_IN_GATEWAY."""
    return Path(os.environ.get("OPENWAF_UPSTREAM_RULES", "/srv/openwaf/upstream")).resolve()


def upstream_check(path):
    """Refuse a staged rule set that is missing, of another release or changed since staging."""
    path = Path(path)
    try:
        manifest = json.loads((path / stage.MANIFEST).read_text())
    except (OSError, ValueError):
        return ["UPSTREAM_MISSING:no staged manifest"]
    if manifest.get("crsVersion") != CRS_VERSION or manifest.get("image") != IMAGE:
        return [f"UPSTREAM_VERSION:staged {manifest.get('crsVersion')}, expected {CRS_VERSION}"]
    if not (path / "crs-setup.conf").is_file() or not any((path / "rules").glob("*.conf")):
        return ["UPSTREAM_MISSING:crs-setup.conf or rules are absent"]
    found = {p.relative_to(path).as_posix() for p in path.rglob("*") if p.is_file() and p.name != stage.MANIFEST}
    changed = [name for name in sorted(found | set(manifest["files"]))
               if name not in found or name not in manifest["files"]
               or "sha256:" + hashlib.sha256((path / name).read_bytes()).hexdigest() != manifest["files"][name]]
    return [f"UPSTREAM_CHANGED:{name}" for name in changed]


def active(state):
    try:
        return json.loads((Path(state) / "current" / "release.json").read_text())
    except FileNotFoundError:
        return {"revision": "none", "digest": NONE}


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def docker(*args, **kwargs):
    return subprocess.run(["docker", *map(str, args)], capture_output=True, text=True, timeout=180, **kwargs)


def write(path, data, gid):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data if isinstance(data, bytes) else data.encode())
    os.chown(path, -1, gid)
    path.chmod(0o640)


def share(folder, gid):
    for path in [folder, *folder.rglob("*")]:
        if path.is_dir() and not path.is_symlink():
            os.chown(path, -1, gid)
            path.chmod(0o750)


def point(state, release):
    """Atomically move `current` to a release, or remove it when there was none."""
    if release is None:
        (state / "current").unlink(missing_ok=True)
        return
    temporary = state / f".current-{uuid.uuid4().hex}"
    temporary.symlink_to(f"releases/{release}")
    os.replace(temporary, state / "current")


def identity(policies):
    """Only what the gateway itself knows; owner and support values are the inventory's."""
    image, digest = IMAGE.split("@")
    found = [{"id": "gateway", "kind": "image", "name": "OWASP CRS NGINX gateway", "version": CRS_VERSION,
              "source": image, "digest": digest}]
    found += [{"id": f"gateway-{name}", "kind": "rule-bundle", "name": name,
               "version": loaded["policy"]["revision"], "source": "signed policy bundle",
               "digest": loaded["policy"]["digest"]} for name, loaded in sorted(policies.items())]
    return {"components": found}


def observe(state, gid, result, actor, policies):
    """One allow-listed event per decided attempt: no site values, paths or probe text."""
    word = lambda text: text if re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", text) else "unknown"
    reasons = result["reasons"]
    event = {"eventId": uuid.uuid4().hex, "correlationId": word(result["candidateRevision"]),
             "time": result["checkedAt"], "source": "gateway-validation", "kind": "configuration",
             "actor": actor, "target": "gateway-policy", "action": "activate",
             "result": "succeeded", "activeRevision": word(active(state)["revision"])}
    if reasons:
        code = reasons[0].split(":")[0]
        event["result"] = "failed" if code == "RELOAD" else "denied"
        event["reason"] = word(code.lower())
    if len(policies) == 1:
        event["policyDigest"] = next(iter(policies.values()))["policy"]["digest"]
    path = state / "observations.jsonl"
    with open(path, "a") as log:
        log.write(json.dumps(event, separators=(",", ":")) + "\n")
    os.chown(path, -1, gid)
    path.chmod(0o640)


def assemble(folder, release, document, policies, secrets, resolver, digest, gid, probe):
    target = folder / "releases" / release
    for site in document["sites"]:
        sid, loaded = site["id"], policies[site["policyRef"]]
        crt, key = material.resolve(site["certificateRef"], "tls", secrets)
        trust, = material.resolve(site["origin"]["trustRef"], "trust", secrets)
        write(target / "tls" / f"{sid}.crt", crt.read_bytes(), gid)
        write(target / "tls" / f"{sid}.key", key.read_bytes(), gid)
        write(target / "trust" / f"{sid}.crt", trust.read_bytes(), gid)
        base = f"{render.MOUNT}/releases/{release}"
        write(target / f"{sid}.modsec.conf", render.engine(site, loaded, base, probe), gid)
    for name, loaded in policies.items():
        for file, data in loaded["files"].items():
            write(target / "policies" / name / file, data, gid)
    write(target / "nginx.conf", render.nginx(document, policies, release, resolver, probe), gid)
    write(target / "release.json", json.dumps({"revision": document["revision"], "digest": digest,
                                               "release": release}) + "\n", gid)
    write(target / "site.json", json.dumps(document, indent=2) + "\n", gid)
    write(target / "identity.json", json.dumps(identity(policies), indent=2) + "\n", gid)
    return target


@contextlib.contextmanager
def container(folder, gid):
    """A network-less copy of the gateway serving only the staged candidate."""
    name = f"openwaf-candidate-{uuid.uuid4().hex[:12]}"
    started = docker("run", "-d", "--rm", "--name", name, "--network", "none", "--read-only",
                     "--tmpfs", "/tmp", "--tmpfs", f"{render.LOGS}:uid=101,gid={gid},mode=0750", "--cap-drop", "ALL", "--security-opt", "no-new-privileges:true",
                     "--user", f"101:{gid}", "-v", f"{folder}:{render.MOUNT}:ro",
                     "-v", f"{upstream_path()}:{UPSTREAM_IN_GATEWAY}:ro", "--entrypoint", "sleep",
                     IMAGE, "120")
    if started.returncode:
        raise RuntimeError(started.stderr)
    try:
        yield name
    finally:
        docker("rm", "-f", name)


def nginx(name, *args):
    return docker("exec", name, "nginx", "-c", f"{render.MOUNT}/current/nginx.conf", "-e", "/dev/stderr", *args)


def probe(name, document, policies):
    """Send every probe to every site and compare decision and deciding rule."""
    sent = []
    for site in document["sites"]:
        for item in policies[site["policyRef"]]["probes"]:
            host = site["hostname"]
            command = ["exec", name, "curl", "-ksS", "-m", "10", "-o", "/dev/null", "-D", "-",
                       "--resolve", f"{host}:8443:127.0.0.1", "-X", item["method"]]
            for key, value in item.get("headers", {}).items():
                command += ["-H", f"{key}: {value}"]
            if "body" in item:
                command += ["--data-binary", item["body"]]
            done = docker(*command, f"https://{host}:8443{item['path']}")
            lines = done.stdout.splitlines()
            status = int(lines[0].split()[1]) if lines else 0
            ident = next((l.split(":", 1)[1].strip() for l in lines if l.lower().startswith("x-request-id:")), "")
            sent.append((site, item, status, ident))
    time.sleep(1)
    rules = {}
    for line in docker("logs", name).stdout.splitlines():
        if line.startswith('{"transaction"'):
            transaction = json.loads(line)["transaction"]
            rules[transaction["unique_id"]] = {int(m["details"]["ruleId"]) for m in transaction["messages"]}
    for site, item, status, ident in sent:
        enforcing = policies[site["policyRef"]]["policy"]["mode"] == "enforce"
        matched = rules.get(ident, set())
        if item["expect"] == "allow":
            good = status == 200
        else:
            good = item["ruleId"] in matched and status == (403 if enforcing else 200)
        if not good:
            yield f"PROBE:{site['id']} {item['name']} (status {status}, rules {sorted(matched)})"


def behaviour(staging, release, document, policies, secrets, resolver, digest, gid):
    """Syntax on the real rendering, then decisions on a stubbed-origin rendering."""
    for stubbed in (False, True):
        folder = staging / ("probe" if stubbed else "real")
        assemble(folder, release, document, policies, secrets, resolver, digest, gid, stubbed)
        point(folder, release)
        share(folder, gid)
        with container(folder, gid) as name:
            tested = nginx(name, "-t")
            if tested.returncode:
                detail = next((l for l in tested.stderr.splitlines() if "[emerg]" in l), "rejected")
                return [f"SYNTAX:{detail[:300]}"]
            if stubbed:
                # Run in the foreground of the container's log stream.
                run = docker("exec", "-d", name, "sh", "-c",
                             f"nginx -c {render.MOUNT}/current/nginx.conf -e /proc/1/fd/2 -g 'daemon off;' "
                             ">/proc/1/fd/1 2>/proc/1/fd/2")
                if run.returncode:
                    raise RuntimeError(run.stderr)
                for _ in range(50):
                    if docker("exec", name, "curl", "-sf", "http://127.0.0.1:8081/ready").returncode == 0:
                        break
                    time.sleep(0.2)
                else:
                    return ["SYNTAX:candidate did not start"]
                return list(probe(name, document, policies))
    return []


def check_inputs(state, document, bundles, secrets, public_key, options):
    codes = contracts.check("site", document, {"activeRevision": active(state)["revision"]})
    if codes:
        raise bundle.Refused(*codes)
    policies = {}
    for folder in bundles:
        loaded = bundle.load(folder, public_key, now(), **options)
        if loaded["policy"]["policy"] in policies:
            raise bundle.Refused("DUPLICATE_ID:policy")
        policies[loaded["policy"]["policy"]] = loaded
    used = {s["policyRef"] for s in document["sites"]}
    if used - set(policies):
        raise bundle.Refused("UNKNOWN_POLICY")
    policies = {name: loaded for name, loaded in policies.items() if name in used}
    reasons = list(render.unsafe_values(document, policies))
    for site in document["sites"]:
        maximums = (policies[site["policyRef"]].get("limits") or {}).get("maximums") or {}
        reasons += [f"LIMIT_ABOVE_MAXIMUM:{site['id']} {key}" for key in bundle.LIMIT_KEYS
                    if key in maximums and site["limits"][key] > maximums[key]]
    if reasons:
        raise bundle.Refused(*reasons)
    for site in document["sites"]:
        public = material.resolve(site["certificateRef"], "tls", secrets)
        trust = material.resolve(site["origin"]["trustRef"], "trust", secrets)
        if not public or not trust:
            reasons.append(f"SECRET:{site['id']} reference is absent or malformed")
            continue
        reasons += material.public(public, site["hostname"])
        reasons += material.authority(trust)
    if reasons:
        raise bundle.Refused(*reasons)
    return policies


def reload(compose, state, previous, release, revision):
    """Ask the running gateway to load `current`; restore the previous one if it will not."""
    def gateway(*command):
        return docker("compose", *compose, "exec", "-T", "gateway", *command)

    signal = ["nginx", "-c", f"{render.MOUNT}/current/nginx.conf", "-e", "/dev/stderr", "-s", "reload"]
    gateway(*signal)
    for _ in range(40):
        ready = gateway("curl", "-sf", "http://127.0.0.1:8081/ready")
        if ready.returncode == 0 and json.loads(ready.stdout)["release"] == release:
            time.sleep(0.5)
            return True
        time.sleep(0.25)
    point(state, previous)
    gateway(*signal)
    return False


def activate(state, document, bundles, secrets, public_key, compose=None, resolver="127.0.0.11",
             gid=None, allow_test_rules=False, allow_detection=False, actor=None):
    state = Path(state).resolve()
    gid = int(os.environ.get("OPENWAF_GID", os.getgid())) if gid is None else gid
    (state / "releases").mkdir(parents=True, exist_ok=True)
    share(state, gid)
    with open(state / "lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        before = active(state)
        digest, reasons, policies = None, [], {}
        staging = Path(tempfile.mkdtemp(prefix=".staging-", dir=state))
        try:
            reasons = upstream_check(upstream_path())
            if reasons:
                raise bundle.Refused(*reasons)
            options = {"allow_test_rules": allow_test_rules, "allow_detection": allow_detection}
            policies = check_inputs(state, document, bundles, secrets, public_key, options)
            signed = {n: [p["policy"], p["rate"], p["limits"], p["probes"]] for n, p in policies.items()}
            summary = json.dumps([document, signed], sort_keys=True).encode()
            for site in document["sites"]:
                for ref, kind in ((site["certificateRef"], "tls"), (site["origin"]["trustRef"], "trust")):
                    for path in material.resolve(ref, kind, secrets):
                        summary += hashlib.sha256(path.read_bytes()).digest()
            digest = "sha256:" + hashlib.sha256(summary).hexdigest()
            release = f"{document['revision']}-{digest[7:19]}"
            reasons = behaviour(staging, release, document, policies, secrets, resolver, digest, gid)
            if not reasons:
                final = state / "releases" / release
                if not final.exists():
                    os.rename(staging / "real" / "releases" / release, final)
                point(state, release)
                if compose and not reload(compose, state, before.get("release"), release, document["revision"]):
                    reasons = ["RELOAD:the running gateway kept the previous release"]
        except bundle.Refused as refused:
            reasons = refused.reasons
        finally:
            shutil.rmtree(staging, ignore_errors=True)
        result = {"candidateRevision": str(document.get("revision", "unknown")),
                  "result": "rejected" if reasons else "accepted",
                  "expectedActiveDigest": before["digest"], "effectiveDigest": active(state)["digest"],
                  "reasons": reasons, "checkedAt": now()}
        if digest:
            result["candidateDigest"] = digest
        observe(state, gid, result, actor or f"uid-{os.getuid()}", policies)
        return {"schemaVersion": "1.0.0", **result}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("state", "site", "secrets", "public-key"):
        parser.add_argument(f"--{name}", required=True)
    parser.add_argument("--bundle", action="append", required=True)
    parser.add_argument("--resolver", default="127.0.0.11")
    parser.add_argument("--actor", help="who asked for this change; default the calling user ID")
    parser.add_argument("--allow-detection", action="store_true", help="replica use only")
    parser.add_argument("--allow-test-rules", action="store_true", help="replica use only")
    parser.add_argument("--compose", nargs=argparse.REMAINDER, help="compose arguments of the running gateway")
    a = parser.parse_args()
    try:
        result = activate(a.state, json.loads(Path(a.site).read_text()), a.bundle, a.secrets, a.public_key,
                          compose=a.compose, resolver=a.resolver, allow_detection=a.allow_detection,
                          allow_test_rules=a.allow_test_rules, actor=a.actor)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"could not run: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result["result"] == "accepted" else 1


if __name__ == "__main__":
    sys.exit(main())
