"""The real activator of request_service: the 002 validator, then 001 admission.

The validator runs as its own command, with the signed policy bundles, secrets
and verification key the host was configured with. Nothing in a request can
choose them.
"""
import json
import os
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

VALIDATOR = Path(__file__).resolve().parents[2] / "gateway/validation/activate.py"
# Appended: that folder also has an activate.py, which must not shadow the one here.
sys.path.append(str(VALIDATOR.parent))
import bundle  # noqa: E402
import contracts  # noqa: E402
sys.path.append(str(VALIDATOR.parents[1] / "tls"))
import material  # noqa: E402

MOUNT = "/etc/openwaf"  # as deploy/gateway/sites/render.py, whose name 001's own render shadows here
LIMITS = ("bodyBytes", "connectSeconds", "readSeconds")


def approved_limits(folder):
    """Limit defaults and maximums from the signed settings of a verified bundle, or None.
    No number is assumed: a bundle without a complete, ordered set carries none."""
    try:
        limits = json.loads((Path(folder) / "settings.json").read_text())["limits"]
        found = {group: {k: limits[group][k] for k in LIMITS} for group in ("defaults", "maximums")}
        whole = all(type(v) is int and v >= 1 for group in found.values() for v in group.values())
        return found if whole and all(found["defaults"][k] <= found["maximums"][k] for k in LIMITS) else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def command_line(command):
    done = subprocess.run(command, capture_output=True, text=True, timeout=600)
    return done.returncode, done.stdout or done.stderr


class ApplianceActivator:
    def __init__(self, control, gateway_state, work, bundles, secrets, public_key, compose=(), run=command_line):
        self.control, self.gateway, self.work = control, Path(gateway_state), Path(work)
        self.bundles, self.secrets, self.public_key = list(bundles), secrets, public_key
        self.compose, self.run = list(compose), run

    def exclusive(self):
        """One lock with the assessment timer and manual activate.py."""
        return self.control.locked()

    def _state(self):
        return self.control._read()

    def _served(self):
        try:
            return json.loads((self.gateway / "current/release.json").read_text())["revision"]
        except FileNotFoundError:
            return "none"

    def active(self):
        """The revision both the gateway and the admission record name, else None."""
        served = self._served()
        return served if served == (self._state()["active"] or "none") else None

    def origins(self):
        config = self._state()["activeConfig"] or {"families": {}}
        return {(o["address"], o["port"]) for family in config["families"].values() if family
                for o in family["origins"]}

    def site(self):
        """The served site document, or None when there is none or it cannot be confirmed."""
        revision = self.active()
        if revision in (None, "none"):
            return None
        try:
            document = json.loads((self.gateway / "current/site.json").read_text())
            if contracts.check("site", document, {}) or document["revision"] != revision or not all(
                    material.REFERENCE.fullmatch(s["origin"]["trustRef"]) for s in document["sites"]):
                return None
        except (OSError, ValueError):
            return None
        return document

    def trust_references(self):
        """Names of the unexpired origin authorities on this host; never their content."""
        found = []
        for path in sorted(Path(self.secrets, "trust").glob("*.crt")):
            reference = f"secret:trust/{path.stem}"
            paths = material.resolve(reference, "trust", self.secrets)
            if paths and not list(material.authority(paths)):
                found.append(reference)
        return found

    def policies(self):
        """The signed bundles the validator would accept now. A repeated name refuses all."""
        found = []
        for folder in self.bundles:
            try:
                now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                policy = bundle.load(folder, self.public_key, now)["policy"]
            except (bundle.Refused, OSError, ValueError, KeyError, TypeError) as error:
                print(f"bundle not offered: {folder}: {type(error).__name__}: {error}", file=sys.stderr)
                continue
            found.append({"name": policy["policy"], "revision": policy["revision"],
                          "digest": policy["digest"], "mode": policy["mode"],
                          "limits": approved_limits(folder)})
        names = [p["name"] for p in found]
        if len(set(names)) != len(names):
            print("no policy offered: two bundles carry one name", file=sys.stderr)
            return []
        return sorted(found, key=lambda p: p["name"])

    def activate(self, document):
        state = self._state()
        if state["state"] != "admitted":
            return "refused", ["NOT_ADMITTED"]
        self.work.mkdir(parents=True, exist_ok=True)
        site = self.work / "site.json"
        site.write_text(json.dumps(document))
        served = self._release()
        command = [sys.executable, "-I", str(VALIDATOR), "--state", str(self.gateway), "--site", str(site),
                   "--secrets", str(self.secrets), "--public-key", str(self.public_key)]
        for folder in self.bundles:
            command += ["--bundle", str(folder)]
        if self.compose:
            command += ["--compose", *self.compose]  # takes the rest of the line
        code, output = self.run(command)
        if code == 1:
            return "refused", json.loads(output)["reasons"]
        if code != 0:
            raise RuntimeError(f"validator could not run: {output[:500]}")
        self.control.stage({**state["activeConfig"], "approvedRevision": document["revision"]}, state["active"])
        admitted = self.control.activate()["state"] == "admitted"
        return ("applied", []) if admitted else self._restore(state["active"], served)

    def _release(self):
        """The release folder `current` names, or None."""
        try:
            return os.readlink(self.gateway / "current")
        except OSError:
            return None

    def _restore(self, previous, release):
        """After a refused admission: serve the previous release again and readmit it through
        the 001 rollback gate. Anything short of that leaves the appliance isolated."""
        failed = "isolated", ["NOT_ADMITTED"]
        if previous is None or release is None:
            return failed
        try:
            temporary = self.gateway / f".current-{uuid.uuid4().hex}"
            temporary.symlink_to(release)
            os.replace(temporary, self.gateway / "current")
            if not self._reload():
                return failed
            restored = self.control.revert([previous])["state"] == "admitted" and self.active() == previous
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
            print(f"restore failed: {type(error).__name__}: {error}", file=sys.stderr)
            return failed
        return ("refused", ["POST_SWITCH_FAILED", "RESTORED"]) if restored else failed

    def _reload(self):
        """True once the running gateway serves what `current` names; without one, nothing to load."""
        if not self.compose:
            return True
        wanted = json.loads((self.gateway / "current/release.json").read_text())["release"]
        gateway = ["docker", "compose", *self.compose, "exec", "-T", "gateway"]
        self.run([*gateway, "nginx", "-c", f"{MOUNT}/current/nginx.conf", "-e", "/dev/stderr", "-s", "reload"])
        for _ in range(40):
            code, output = self.run([*gateway, "curl", "-sf", "http://127.0.0.1:8081/ready"])
            if code == 0 and json.loads(output).get("release") == wanted:
                return True
            time.sleep(0.25)
        return False

    def reconcile(self, expected, candidate):
        state, current = self._state(), self.active()
        if state["state"] == "admitted" and current == candidate:
            return "applied"
        if state["state"] == "admitted" and current == expected:
            return "unchanged"
        if state["activeConfig"] or state["candidate"]:
            self.control.isolate()
        return "isolated"
