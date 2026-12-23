#!/usr/bin/env python3
"""Stage, activate, inspect and revert the appliance revision (FR-001-06).

    activate.py --state DIR stage network.json --expected REVISION|none
    activate.py --state DIR activate | boot | isolate | assess | inspect
    activate.py --state DIR revert --eligible REVISION...

Published traffic is admitted only when the loaded rules match, no unexpected
listener exists and the readiness command (002) succeeds for the revision.
Anything else leaves the route closed. Runs on the host as root, never in a
container. Exit 0 admitted or reported, 1 isolated, 2 refused.
"""
import argparse
import contextlib
import fcntl
import functools
import json
import os
import re
import shlex
import subprocess
import sys
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "network"))
import render  # noqa: E402

STAMP = "%Y-%m-%dT%H:%M:%SZ"
DAY = timedelta(hours=24)
JUMPS = (("INPUT", "OPENWAF-INPUT"), ("DOCKER-USER", "OPENWAF-FORWARD"), ("OUTPUT", "OPENWAF-OUTPUT"))
UNSET = object()
SAFE_REVISION = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


class Stale(Exception):
    pass


def rule_differences(wanted, saved):
    """Compare rendered rules with `iptables -S` output."""
    lines = [l.strip() for l in saved.splitlines()]
    found = []
    for chain in ("OPENWAF-INPUT", "OPENWAF-FORWARD", "OPENWAF-OUTPUT"):
        prefix = f"-A {chain} "
        want = [l for l in wanted.splitlines() if l.startswith(prefix)]
        have = [l for l in lines if l.startswith(prefix)]
        if want != have:
            changed = sorted(set(want) ^ set(have)) or [f"{chain} order differs"]
            found += changed
    for parent, child in JUMPS:
        first = next((l for l in lines if l.startswith(f"-A {parent} ")), None)
        if first != f"-A {parent} -j {child}":
            found.append(f"{parent} does not begin with the jump to {child}")
    admit = [l for l in lines if l.startswith("-A OPENWAF-ADMIT ")]
    if admit not in ([], ["-A OPENWAF-ADMIT -j ACCEPT"]):
        found.append("unexpected admission rules")
    return found


def unexpected_listeners(config, ss_output):
    """Listeners from `ss -H -lntu` that are neither loopback nor approved."""
    approved = set()
    for family in filter(None, config["families"].values()):
        service, management = family["serviceAddress"], family["managementAddress"]
        approved |= {(service, "443"), (management, "443")}
        approved |= {(j["address"], "22") for j in family.get("jumpHosts") or [{"address": management}]}
        if config["redirectPort80"]:
            approved.add((service, "80"))
    found = []
    for line in ss_output.splitlines():
        fields = line.split()
        if len(fields) < 5:
            continue
        host, port = fields[4].rsplit(":", 1)
        bare = host.strip("[]").split("%")[0]
        if bare.startswith("127.") or bare == "::1" or bare.startswith("fe80:") or (bare, port) in approved:
            continue
        found.append(fields[4])
    return found


class LinuxHost:
    def __init__(self, readiness_command):
        self.readiness_command = readiness_command

    @staticmethod
    def run(*command, check=True, **kwargs):
        return subprocess.run(command, capture_output=True, text=True, timeout=60, check=check, **kwargs)

    def load(self, rules):
        for family, tool in (("ipv4", "iptables"), ("ipv6", "ip6tables")):
            self.run(tool, "-w", "-N", "DOCKER-USER", check=False)
            self.run(f"{tool}-restore", "-w", "--noflush", input=rules[family])
            for parent, child in JUMPS:
                # Insert first, then remove later copies: never a moment without the jump.
                self.run(tool, "-w", "-I", parent, "1", "-j", child)
                numbers = [n for n, line in enumerate(
                    (l for l in self.run(tool, "-w", "-S", parent).stdout.splitlines() if l.startswith("-A ")), 1)
                    if line == f"-A {parent} -j {child}" and n > 1]
                for number in reversed(numbers):
                    self.run(tool, "-w", "-D", parent, str(number))

    def differences(self, rules):
        found = []
        for family, tool in (("ipv4", "iptables"), ("ipv6", "ip6tables")):
            found += [f"{family}: {d}" for d in rule_differences(rules[family], self.run(tool, "-w", "-S").stdout)]
        return found

    def unexpected_listeners(self, config):
        return unexpected_listeners(config, self.run("ss", "-H", "-lntu").stdout)

    def readiness(self, revision):
        if not self.readiness_command:
            return False
        return self.run(*self.readiness_command, revision, check=False).returncode == 0

    def set_gate(self, config, open_):
        for family, tool in (("ipv4", "iptables"), ("ipv6", "ip6tables")):
            self.run(tool, "-w", "-F", "OPENWAF-ADMIT")
            if open_ and config["families"][family]:
                self.run(tool, "-w", "-A", "OPENWAF-ADMIT", "-j", "ACCEPT")


def exclusive(method):
    @functools.wraps(method)
    def held(self, *args, **kwargs):
        with self.locked():
            return method(self, *args, **kwargs)
    return held


class Controller:
    def __init__(self, folder, host, snapshot=None, judge=None):
        """`snapshot(revision)` returns the inventory document to keep with an admission, or None
        when none can be read. Without it no admission has a snapshot, so no rollback is allowed.
        `judge(document)` lists the components blocked on the day of a rollback (support dates
        keep running after admission); a rollback is refused when it lists any."""
        self.path, self.host = Path(folder) / "activation.json", host
        self.snapshots = self.path.parent / "inventory"
        self.snapshot, self.judge = snapshot, judge
        self._held = threading.local()

    @contextlib.contextmanager
    def locked(self):
        """Hold the admission record against every other process; may be nested."""
        if getattr(self._held, "depth", 0):
            yield
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path.parent / "lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self._held.depth = 1
            try:
                yield
            finally:
                self._held.depth = 0

    def _read(self):
        try:
            return json.loads(self.path.read_text())
        except FileNotFoundError:
            return {"state": "isolated", "active": None, "activeConfig": None, "previousConfig": None,
                    "candidate": None, "assessedAt": None, "reasons": []}

    def _write(self, state):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        with open(temporary, "w", encoding="utf-8") as handle:
            json.dump(state, handle, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, self.path)
        return state

    def _failures(self, config, rules):
        reasons = [f"rules: {d}" for d in self.host.differences(rules)]
        reasons += [f"listener: {l}" for l in self.host.unexpected_listeners(config)]
        if not self.host.readiness(config["approvedRevision"]):
            reasons.append("protection is not ready")
        return reasons

    def _save_snapshot(self, revision):
        """Keep the inventory seen at this admission; a missing one removes any older copy."""
        if not SAFE_REVISION.fullmatch(revision):
            return
        target = self.snapshots / f"{revision}.json"
        try:
            document = self.snapshot(revision) if self.snapshot else None
            if document is None:
                target.unlink(missing_ok=True)
                return
            self.snapshots.mkdir(parents=True, exist_ok=True)
            temporary = target.with_suffix(".tmp")
            with open(temporary, "w", encoding="utf-8") as handle:
                json.dump(document, handle, indent=2)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, target)
        except (OSError, ValueError, TypeError, KeyError, ImportError) as error:
            # Admission stands; the rollback gate then refuses this revision.
            print(f"inventory snapshot not saved for {revision}: {error}", file=sys.stderr)

    def _snapshot_refusal(self, revision):
        """Why a rollback to `revision` is refused on its inventory snapshot, or None."""
        if not SAFE_REVISION.fullmatch(revision):
            return f"no inventory snapshot for predecessor {revision!r}"
        try:
            document = json.loads((self.snapshots / f"{revision}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return f"inventory snapshot missing for predecessor {revision}"
        if not isinstance(document, dict) or document.get("revision") != revision:
            return f"inventory snapshot does not describe predecessor {revision}"
        blocked = document.get("blocked")
        if not isinstance(blocked, list):
            return f"inventory snapshot for predecessor {revision} is incomplete"
        try:
            blocked = blocked + (list(self.judge(document)) if self.judge else [])
        except (OSError, ValueError, TypeError, KeyError, ImportError) as error:
            return f"inventory snapshot for predecessor {revision} could not be judged: {error}"
        if blocked:
            return f"inventory blocked for predecessor {revision}: {', '.join(map(str, blocked))}"
        return None

    def _close(self, state, reasons):
        if state["activeConfig"] or state["candidate"]:
            try:
                self.host.set_gate(state["activeConfig"] or state["candidate"], False)
            except (OSError, subprocess.SubprocessError) as error:
                reasons = reasons + [f"gate: {error}"]
        state.update(state="isolated", reasons=reasons)
        return self._write(state)

    @exclusive
    def stage(self, config, expected):
        state = self._read()
        if expected != state["active"]:
            raise Stale(f"expected {expected}, active is {state['active']}")
        rules = render.render(config)
        if not state["active"]:
            self.host.load(rules)  # nothing is admitted yet, so close before anything is published
        state["candidate"] = config
        return self._write(state)

    def _admit(self, state, config):
        try:
            rules = render.render(config)
            self.host.load(rules)  # loading always closes the gate
            reasons = self._failures(config, rules)
            if not reasons:
                self.host.set_gate(config, True)
        except (OSError, subprocess.SubprocessError, render.Refused) as error:
            reasons = [f"{type(error).__name__}: {error}"]
        if reasons:
            return self._close(state, reasons)
        released = state["active"] != config["approvedRevision"]
        if released:
            state["previousConfig"] = state["activeConfig"]
        state.update(state="admitted", reasons=[], active=config["approvedRevision"], activeConfig=config,
                     candidate=None, assessedAt=None)  # a change makes an assessment due
        self._write(state)
        self._save_snapshot(config["approvedRevision"])
        if released:
            self._signal_release(config["approvedRevision"])
        return state

    def _signal_release(self, revision):
        """Tell the 005 jobs, where installed, that there is something new to assess."""
        folder = self.path.parent / "maintenance"
        if not folder.is_dir():
            return
        try:
            temporary = folder / "release.tmp"
            temporary.write_text(json.dumps({"revision": revision}))
            os.replace(temporary, folder / "release.json")
        except OSError as error:  # the 12-hour timer still covers it; admission stands
            print(f"release not signalled: {error}", file=sys.stderr)

    @exclusive
    def activate(self):
        state = self._read()
        if not state["candidate"]:
            raise Stale("nothing is staged")
        return self._admit(state, state["candidate"])

    @exclusive
    def boot(self):
        state = self._read()
        if not state["activeConfig"]:
            return self._close(state, ["no admitted revision"])
        return self._admit(state, state["activeConfig"])

    def isolate(self):
        """Load the closed rules; used before the container runtime starts."""
        def close():
            state = self._read()
            config = state["activeConfig"] or state["candidate"]
            if not config:
                raise Stale("no configuration to isolate with")
            self.host.load(render.render(config))
            return state

        close()  # at once: closing must not wait for an activation in progress
        with self.locked():  # and again afterwards, so that activation cannot reopen it
            return self._close(close(), ["isolated on request"])

    @exclusive
    def revert(self, eligible):
        state = self._read()
        # After a failed change the last admitted revision is the predecessor.
        previous = state["activeConfig"] if state["candidate"] else state["previousConfig"]
        state["candidate"] = None
        if not previous or previous["approvedRevision"] not in eligible:
            return self._close(state, ["no eligible predecessor"])
        refusal = self._snapshot_refusal(previous["approvedRevision"])
        if refusal:
            return self._close(state, [refusal])
        return self._admit(state, previous)

    @exclusive
    def assess(self, now):
        state = self._read()
        state["assessedAt"] = now
        if state["state"] != "admitted":
            return self._write(state)
        config = state["activeConfig"]
        try:
            reasons = self._failures(config, render.render(config))
        except (OSError, subprocess.SubprocessError) as error:
            reasons = [f"{type(error).__name__}: {error}"]
        return self._close(state, reasons) if reasons else self._write(state)

    def inspect(self, now=None, advisoriesAt=UNSET):
        state = self._read()
        moment = datetime.strptime(now, STAMP) if now else datetime.now(timezone.utc).replace(tzinfo=None)
        old = lambda stamp: stamp is None or moment - datetime.strptime(stamp, STAMP) > DAY
        report = {k: state[k] for k in ("state", "active", "reasons", "assessedAt")}
        report["assessmentStale"] = old(state["assessedAt"])
        if advisoriesAt is not UNSET:
            report["advisoriesStale"] = old(advisoriesAt)
        return report


def inventory_snapshot(folder, policy_path):
    """Snapshot reader and judge for the host, from the live and recovery inventories and the support policy."""
    def support_status(live, recovery):
        sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools/inventory"))
        import support  # noqa: E402

        policy = json.loads(policy_path.read_text(encoding="utf-8"))
        return support.status(policy, live, recovery, datetime.now(timezone.utc).date())

    def take(revision):
        live = json.loads((folder / "live.json").read_text(encoding="utf-8"))
        recovery = json.loads((folder / "recovery.json").read_text(encoding="utf-8"))
        return {"revision": revision, "savedAt": datetime.now(timezone.utc).strftime(STAMP),
                "blocked": support_status(live, recovery)["blocked"], "live": live, "recovery": recovery}

    def judge(document):
        return support_status(document["live"], document["recovery"])["blocked"]

    return take, judge


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--state", default="/var/lib/openwaf")
    parser.add_argument("--readiness", default=os.environ.get("OPENWAF_READINESS", ""),
                        help="command given the revision; exit 0 means protection is ready")
    parser.add_argument("command", choices="stage activate boot isolate assess inspect revert".split())
    parser.add_argument("config", nargs="?")
    parser.add_argument("--expected")
    parser.add_argument("--eligible", nargs="*", default=[])
    parser.add_argument("--inventory", default="/srv/openwaf/inventory",
                        help="folder holding live.json and recovery.json, read at each admission")
    parser.add_argument("--support", default=str(Path(__file__).resolve().parents[3] / "policies/support.json"))
    args = parser.parse_args(argv)
    take, judge = inventory_snapshot(Path(args.inventory), Path(args.support))
    control = Controller(args.state, LinuxHost(shlex.split(args.readiness)), snapshot=take, judge=judge)
    try:
        if args.command == "stage":
            expected = None if args.expected == "none" else args.expected
            result = control.stage(json.loads(Path(args.config).read_text()), expected)
        elif args.command == "assess":
            result = control.assess(datetime.now(timezone.utc).strftime(STAMP))
        elif args.command == "revert":
            result = control.revert(args.eligible)
        else:
            result = getattr(control, args.command)()
    except (Stale, render.Refused, OSError, ValueError, TypeError, subprocess.SubprocessError) as error:
        print(f"REFUSED {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(json.dumps({k: v for k, v in result.items() if not k.endswith(("Config", "candidate"))}, indent=2))
    closed = result["state"] == "isolated" and args.command in ("activate", "boot", "assess", "revert")
    return 1 if closed else 0


if __name__ == "__main__":
    sys.exit(main())
