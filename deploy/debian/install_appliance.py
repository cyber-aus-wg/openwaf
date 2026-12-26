#!/usr/bin/env python3
"""Install the OpenWAF appliance on a Debian 13 host (001 T008, FR-001-06, FR-001-09).

    install_appliance.py --network NETWORK.json --environment SITE.env \\
        --gateway-site SITE.json --gateway-bundle DIR --gateway-secrets DIR --policy-key PUB \\
        [--expected REVISION|none] [--service NAME ...] [--wizard-env FILE] [--allow-test-rules] [--apply]

Without --apply it checks every input and prints the plan; nothing is written. With
--apply the steps run in the order below, and the first failure stops the run, so a
failed stage or start never reaches activation. Routes stay closed unless activation
reports admitted. Site values are only the files named on the command line; none is
invented here. The 005 host jobs and the wizard's volume are separate, optional steps.

Steps: preflight, release, site-files, packages, upstream-rules, gateway-activate, stage,
units, environment, start, activate, adapter-job, and wizard when --wizard-env is given.
Exit 0 completed or plan shown, 1 refused.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

RELEASE = ("compose.yaml", "deploy", "tools", "policies", "schemas")
OPT = "/opt/openwaf"
SRV = "/srv/openwaf"
PRODUCER_DIR = f"{SRV}/producer-logs"
# The folder the gateway mounts read-only (deploy/gateway/compose.yaml) and activation verifies.
UPSTREAM_DIR = f"{SRV}/upstream"
RESULTS_DIR = f"{SRV}/activation/results"
GATEWAY_GID = "101"
# The reserved setup API identity (deploy/appliance/compose_policy.py).
SETUP_ID = "8060"
# Release folders the monitoring fragment mounts from the site folder (004).
MONITORING_FILES = ("adapter", "exporter", "prometheus", "grafana")
READINESS = "/usr/bin/python3 -I /opt/openwaf/deploy/appliance/activation/readiness.py"
ACTIVATE = f"{OPT}/deploy/appliance/activation/activate.py"
COMPOSE_ENV = "/etc/openwaf/compose.env"
ACTIVATION_ENV = "/etc/openwaf/activation.env"
NETWORK_COPY = "/etc/openwaf/network.json"
STATE = "/var/lib/openwaf"
COMPOSE_FILE = f"{OPT}/compose.yaml"
ALWAYS_UNITS = ("openwaf-isolate.service", "openwaf-admit.service", "openwaf-assess.service",
                "openwaf-assess.timer", "openwaf-activation-adapter.service", "openwaf-activation-adapter.path",
                "openwaf-grants.service", "openwaf-maintenance-adapter.service", "openwaf-maintenance-adapter.timer",
                "openwaf-access-adapter.service", "openwaf-access-adapter.timer",
                "openwaf-support.service", "openwaf-support.timer",
                "openwaf-policy-check.service", "openwaf-policy-check.timer",
                "openwaf-rules-refresh.service", "openwaf-rules-refresh.timer",
                "openwaf-process-adapter.service", "openwaf-process-adapter.timer")
ENABLE_UNITS = ("openwaf-isolate.service", "openwaf-admit.service", "openwaf-assess.timer",
                "openwaf-support.timer", "openwaf-policy-check.timer", "openwaf-rules-refresh.timer",
                "openwaf-process-adapter.timer")
# Started by the adapter-job step: the watcher keeps administrator membership to the grants (FR-003-03).
SUPERVISED_UNITS = ("openwaf-grants.service", "openwaf-maintenance-adapter.timer", "openwaf-access-adapter.timer")
IDENTITY = f"{SRV}/identity"
GRANT_STORE = f"{IDENTITY}/grants.json"
REVOCATION_LIST = f"{IDENTITY}/revocations.json"
USER_FILE = f"{IDENTITY}/users/users.yml"
SECRETS = ("session_secret", "storage_key", "reset_secret")
WIZARD_UNITS = ("openwaf-activation.service", "openwaf-activation.path")
UNIT_SOURCE = "deploy/debian/systemd"
STEPS = ("preflight", "release", "site-files", "packages", "upstream-rules", "gateway-activate", "stage", "units",
         "environment", "start", "activate", "adapter-job")


class Refused(Exception):
    pass


def existing_installation():
    """Names of host bridges and Compose networks an OpenWAF installation already owns (H-14)."""
    found = []
    try:
        links = subprocess.run(["ip", "-o", "link", "show"], capture_output=True, text=True, check=False)
    except OSError as error:
        # Fail closed: bridges that cannot be listed cannot be ruled out (H-14).
        raise Refused(f"cannot check for an existing installation: {error}")
    try:
        networks = subprocess.run(["docker", "network", "ls", "--format", "{{.Name}}"],
                                  capture_output=True, text=True, check=False)
        names = networks.stdout.split()
    except OSError:
        names = []  # no Docker means no Compose networks; the preflight's `docker compose version` refuses later
    for line in links.stdout.splitlines():
        name = line.split(":", 2)[1].strip().split("@")[0] if ":" in line else ""
        if name.startswith("owaf"):
            found.append(name)
    found += [n for n in names if n.startswith("openwaf_") or n.startswith("openwaf-")]
    return sorted(set(found))


class Options:
    def __init__(self, source, root, network, environment, gateway_site, gateway_bundle, gateway_secrets,
                 policy_key, expected="none", services=(), wizard_env=None, allow_test_rules=False,
                 privileged=True, existing=None):
        self.source, self.root = Path(source), Path(root)
        self.network, self.environment = Path(network), Path(environment)
        self.gateway_site, self.gateway_bundle = Path(gateway_site), [Path(b) for b in gateway_bundle]
        self.gateway_secrets, self.policy_key = Path(gateway_secrets), Path(policy_key)
        self.expected, self.services = expected, list(services)
        self.wizard_env = Path(wizard_env) if wizard_env else None
        self.allow_test_rules, self.privileged = allow_test_rules, privileged
        self.existing = existing


def run_command(argv, env=None):
    """Run one host command; return its exit code. Output goes to the operator's terminal."""
    merged = dict(os.environ, **(env or {}))
    print("+ " + " ".join(argv), file=sys.stderr, flush=True)
    return subprocess.run(argv, env=merged, check=False).returncode


class Installer:
    def __init__(self, options, runner=run_command):
        self.o = options
        self.run = runner
        self.completed = []

    # Paths below the target root; the commands themselves always name the installed locations.
    def at(self, path):
        return self.o.root / path.lstrip("/")

    def command(self, argv, env=None):
        code = self.run(argv, env)
        if code:
            raise Refused(f"{argv[0]} exited {code}: {' '.join(argv[:4])}")

    def preflight(self):
        if not self.o.privileged:
            raise Refused("run the installer as root")
        # One installation per host (review.md H-14): refuse before anything is written.
        probe = self.o.existing if self.o.existing is not None else existing_installation
        present = probe()
        if present:
            raise Refused(f"an OpenWAF installation already exists on this host: {', '.join(present)}")
        if not (self.o.source / "compose.yaml").is_file() or not (self.o.source / "deploy").is_dir():
            raise Refused("the source is not an OpenWAF release (compose.yaml and deploy/ are needed)")
        required = [self.o.network, self.o.environment, self.o.gateway_site, self.o.gateway_secrets,
                    self.o.policy_key, *self.o.gateway_bundle]
        if self.o.wizard_env:
            required.append(self.o.wizard_env)
        missing = [str(p) for p in required if not p.exists()]
        if missing:
            raise Refused(f"missing input: {missing[0]}")
        try:
            network = json.loads(self.o.network.read_text())
        except (OSError, ValueError):
            raise Refused("the network file is not JSON")
        if not isinstance(network.get("approvedRevision"), str) or not network["approvedRevision"]:
            raise Refused("the network file has no approved revision")
        if not self.o.expected:
            raise Refused("--expected must name the revision being replaced, or none")
        for line in self.environment_lines():
            key, _, value = line.partition("=")
            if key == "PRODUCER_LOGS" and value != PRODUCER_DIR:
                raise Refused(f"PRODUCER_LOGS must be {PRODUCER_DIR}: the host adapter writes there")
            if key == "OPENWAF_UPSTREAM_RULES" and value != UPSTREAM_DIR:
                raise Refused(f"OPENWAF_UPSTREAM_RULES must be {UPSTREAM_DIR}: the rules are staged there")
            if key == "OPENWAF_GID" and value != GATEWAY_GID:
                raise Refused(f"OPENWAF_GID must be {GATEWAY_GID}: the gateway group")
        self.command(["docker", "compose", "version"])

    def environment_lines(self):
        return [l for l in self.o.environment.read_text().splitlines() if l and not l.startswith("#")]

    def release(self):
        target = self.at(OPT)
        target.mkdir(parents=True, exist_ok=True)
        for name in RELEASE:
            origin, copy = self.o.source / name, target / name
            if origin.is_dir():
                shutil.rmtree(copy, ignore_errors=True)
                shutil.copytree(origin, copy, ignore=shutil.ignore_patterns("__pycache__"))
            else:
                shutil.copyfile(origin, copy)

    def site_files(self):
        for name in MONITORING_FILES:
            target = self.at(f"{SRV}/monitoring/{name}")
            shutil.rmtree(target, ignore_errors=True)
            shutil.copytree(self.o.source / "deploy/monitoring" / name, target,
                            ignore=shutil.ignore_patterns("__pycache__"))
        for folder in (f"{SRV}/gateway", f"{SRV}/producer-logs", f"{SRV}/activation/results",
                       f"{SRV}/evidence", f"{SRV}/inventory"):
            self.at(folder).mkdir(parents=True, exist_ok=True)
        self.at(f"{SRV}/producer-logs").chmod(0o755)
        self.at(f"{SRV}/activation/results").chmod(0o755)
        self.command(["chgrp", GATEWAY_GID, f"{SRV}/gateway"])
        # The composition mounts these whether or not the wizard may activate; tmpfiles.d states the same.
        written = [f"{SRV}/activation/requests", f"{SRV}/activation/candidates"]
        for folder in written:
            self.at(folder).mkdir(parents=True, exist_ok=True)
            self.at(folder).chmod(0o700)
        self.command(["chown", f"{SETUP_ID}:{SETUP_ID}", *written])
        self.identity_files()

    def identity_files(self):
        """Grant store and revocation list, empty to begin; identity configuration shipped as defaults.
        Existing files are never replaced (a restored list must not return access)."""
        identity = self.at(IDENTITY)
        identity.mkdir(parents=True, exist_ok=True)
        self.at(f"{SRV}/management").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(self.o.source / "deploy/management/nginx.conf.template",
                        self.at(f"{SRV}/management/nginx.conf.template"))
        for name in ("configuration.yml", "notifier.yml"):
            target = identity / name
            if not target.exists():
                shutil.copyfile(self.o.source / "deploy/identity" / name, target)
        if not self.at(GRANT_STORE).exists():
            self.at(GRANT_STORE).write_text('{"grants": []}\n')
        if not self.at(REVOCATION_LIST).exists():
            self.at(REVOCATION_LIST).write_text("[]\n")

    def packages(self):
        env = {"DEBIAN_FRONTEND": "noninteractive"}
        self.command(["apt-get", "update", "-qq"], env)
        self.command(["apt-get", "install", "-y", "-qq", "--no-install-recommends",
                      "python3-jsonschema", "python3-yaml", "openssl"], env)

    def upstream_rules(self):
        """Stage the pinned Core Rule Set. A staged set is never merged or replaced here
        (008 replaces it as a whole); gateway activation verifies it against its manifest."""
        if self.at(f"{UPSTREAM_DIR}/MANIFEST.json").is_file():
            return
        self.command(["python3", "-I", f"{OPT}/deploy/gateway/upstream/stage.py", UPSTREAM_DIR])

    def gateway_activate(self):
        argv = ["env", f"OPENWAF_GID={GATEWAY_GID}", "python3", "-I", f"{OPT}/deploy/gateway/validation/activate.py",
                "--state", f"{SRV}/gateway", "--site", str(self.o.gateway_site)]
        for bundle in self.o.gateway_bundle:
            argv += ["--bundle", str(bundle)]
        argv += ["--secrets", str(self.o.gateway_secrets), "--public-key", str(self.o.policy_key)]
        if self.o.allow_test_rules:
            argv.append("--allow-test-rules")
        self.command(argv)

    def stage(self):
        self.at(STATE).mkdir(parents=True, exist_ok=True)
        self.at(STATE).chmod(0o700)
        # The maintenance adapter reads this folder; the 005 host jobs installer owns its contents.
        self.at(f"{STATE}/maintenance").mkdir(parents=True, exist_ok=True)
        target = self.at(NETWORK_COPY)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(self.o.network, target)
        target.chmod(0o600)
        self.command(["python3", "-I", ACTIVATE, "--state", STATE, "stage", NETWORK_COPY,
                      "--expected", self.o.expected])

    def units(self):
        system = self.at("/etc/systemd/system")
        system.mkdir(parents=True, exist_ok=True)
        for unit in ALWAYS_UNITS:
            shutil.copyfile(self.o.source / UNIT_SOURCE / unit, system / unit)
        self.command(["systemctl", "daemon-reload"])
        self.command(["systemctl", "enable", *ENABLE_UNITS])

    def environment(self):
        env_path = self.at(COMPOSE_ENV)
        env_path.parent.mkdir(parents=True, exist_ok=True)
        lines = self.environment_lines()
        keys = {l.partition("=")[0] for l in lines}
        if "OPENWAF_GID" not in keys:
            lines.append(f"OPENWAF_GID={GATEWAY_GID}")
        if "PRODUCER_LOGS" not in keys:
            lines.append(f"PRODUCER_LOGS={PRODUCER_DIR}")
        env_path.write_text("\n".join(lines) + "\n")
        env_path.chmod(0o600)
        activation = self.at(ACTIVATION_ENV)
        activation.write_text(f"OPENWAF_READINESS={READINESS}\n")
        activation.chmod(0o644)

    def start(self):
        argv = ["docker", "compose", "--project-directory", OPT, "--env-file", COMPOSE_ENV, "-f", COMPOSE_FILE,
                "up", "-d", "--wait", "--wait-timeout", "240", *self.o.services]
        self.command(argv)

    def activate(self):
        self.command(["env", f"OPENWAF_READINESS={READINESS}", "python3", "-I", ACTIVATE,
                      "--state", STATE, "activate"])

    def adapter_job(self):
        self.command(["systemctl", "enable", "--now", "openwaf-activation-adapter.path"])
        self.command(["systemctl", "enable", "--now", *SUPERVISED_UNITS])

    def management_status(self):
        """Ready only when the user file, the three identity secrets and the supervised watcher exist (H-16)."""
        missing = [p for p in [USER_FILE, *(f"{IDENTITY}/secrets/{s}" for s in SECRETS)] if not self.at(p).exists()]
        if missing:
            return f"not ready: missing {missing[0]}"
        return "ready"

    def wizard(self):
        for unit in WIZARD_UNITS:
            shutil.copyfile(self.o.source / UNIT_SOURCE / unit, self.at("/etc/systemd/system") / unit)
        volume = self.at("/etc/tmpfiles.d/openwaf-activation.conf")
        volume.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(self.o.source / "deploy/debian/tmpfiles.d/openwaf-activation.conf", volume)
        target = self.at("/etc/openwaf/activation-requests.env")
        shutil.copyfile(self.o.wizard_env, target)
        target.chmod(0o600)
        self.command(["systemd-tmpfiles", "--create", "/etc/tmpfiles.d/openwaf-activation.conf"])
        self.command(["systemctl", "daemon-reload"])
        self.command(["systemctl", "enable", "--now", "openwaf-activation.path"])

    def plan(self):
        names = list(STEPS)
        if self.o.wizard_env:
            names.append("wizard")
        return names

    def apply(self, dry_run=False):
        """Run every step in order. Only preflight is run on a dry run."""
        actions = {"preflight": self.preflight, "release": self.release, "site-files": self.site_files,
                   "packages": self.packages, "upstream-rules": self.upstream_rules,
                   "gateway-activate": self.gateway_activate, "stage": self.stage,
                   "units": self.units, "environment": self.environment, "start": self.start,
                   "activate": self.activate, "adapter-job": self.adapter_job, "wizard": self.wizard}
        management = "not ready: installation has not run"
        for name in self.plan():
            if dry_run and name != "preflight":
                break
            try:
                actions[name]()
            except Refused as error:
                raise Refused(f"step {name} failed: {error}")
            self.completed.append(name)
            if name == "adapter-job":
                management = self.management_status()
        return {"completed": self.completed, "plan": self.plan(), "management": management}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--source", default=str(Path(__file__).resolve().parents[2]))
    parser.add_argument("--root", default="/", help="install below this directory (tests only)")
    parser.add_argument("--network", required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--gateway-site", required=True)
    parser.add_argument("--gateway-bundle", action="append", required=True)
    parser.add_argument("--gateway-secrets", required=True)
    parser.add_argument("--policy-key", required=True)
    parser.add_argument("--expected", default="none")
    parser.add_argument("--service", action="append", default=[], dest="services")
    parser.add_argument("--wizard-env")
    parser.add_argument("--allow-test-rules", action="store_true", help="replica use only")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    options = Options(args.source, args.root, args.network, args.environment, args.gateway_site,
                      args.gateway_bundle, args.gateway_secrets, args.policy_key, args.expected,
                      args.services, args.wizard_env, args.allow_test_rules,
                      privileged=os.geteuid() == 0)
    installer = Installer(options)
    try:
        report = installer.apply(dry_run=not args.apply)
    except Refused as error:
        print(f"refused: {error}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
