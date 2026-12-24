"""T047: the dedicated volume, its host units and the composition rules (FR-001-09)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "deploy/appliance"))

import compose_policy  # noqa: E402

BASE = "/srv/openwaf/activation"


def service(user="8060:8060", *mounts):
    return {"image": "x@sha256:" + "a" * 64, "user": user, "read_only": True, "cap_drop": ["ALL"],
            "security_opt": ["no-new-privileges:true"],
            "deploy": {"resources": {"limits": {"memory": "1", "cpus": "1"}}},
            "volumes": [{"type": "bind", "source": s, "target": "/x", "read_only": ro} for s, ro in mounts]}


def codes(name, user, *mounts):
    return {f.split(":")[1] for f in compose_policy.check({"services": {name: service(user, *mounts)}}, set())}


class Volume(unittest.TestCase):
    def test_setup_api_writes_requests_and_candidates_and_reads_results(self):
        self.assertEqual(set(), codes("setup-api", "8060:8060", (f"{BASE}/requests", False),
                                      (f"{BASE}/candidates", False), (f"{BASE}/results", True)))

    def test_nothing_else_reaches_the_volume(self):
        for name, source, read_only in (
                ("setup-api", f"{BASE}/results", False),       # cannot write results
                ("setup-api", BASE, False),                    # nor replace the folders
                ("setup-api", BASE, True),
                ("management", f"{BASE}/requests", True),
                ("management", f"{BASE}/requests", False),
                ("management", f"{BASE}/x/../requests", True)):
            with self.subTest(name=name, source=source, read_only=read_only):
                user = "8060:8060" if name == "setup-api" else "101:101"
                self.assertIn("ACTIVATION_VOLUME", codes(name, user, (source, read_only)))

    def test_it_cannot_be_reached_from_above(self):
        self.assertIn("HOST_MOUNT", codes("management", "101:101", ("/srv/openwaf", True)))

    def test_the_writer_identity_is_reserved(self):
        self.assertIn("ACTIVATION_IDENTITY", codes("management", "8060:101"))
        self.assertIn("ACTIVATION_IDENTITY", codes("setup-api", "101:101"))

    def test_setup_api_gains_no_other_writable_or_host_mount(self):
        self.assertIn("WRITABLE_MOUNT", codes("setup-api", "8060:8060", ("/srv/openwaf/gateway", False)))
        self.assertIn("RUNTIME_SOCKET", codes("setup-api", "8060:8060", ("/run/docker.sock", True)))

    def test_a_named_volume_cannot_stand_in_for_the_activation_folders(self):
        # Named volumes are not bind mounts; the bind rules alone would let one reach the volume unseen.
        named = {"image": "x@sha256:" + "a" * 64, "user": "101:101", "read_only": True, "cap_drop": ["ALL"],
                 "security_opt": ["no-new-privileges:true"],
                 "deploy": {"resources": {"limits": {"memory": "1", "cpus": "1"}}},
                 "volumes": [{"type": "volume", "source": "openwaf-activation", "target": "/x"}]}
        found = {f.split(":")[1] for f in compose_policy.check({"services": {"management": named}}, set())}
        self.assertIn("ACTIVATION_VOLUME", found)

    def test_a_container_that_mounts_the_volume_publishes_no_listener(self):
        # The writer identity has no listener: a published port would be a way in to the request folders.
        binding = ("127.0.0.1", "9443", "tcp")
        candidate = {"services": {"setup-api": dict(service("8060:8060", (f"{BASE}/requests", False),
                                                          (f"{BASE}/candidates", False),
                                                          (f"{BASE}/results", True)),
                                                    ports=[{"host_ip": "127.0.0.1", "published": "9443"}])}}
        found = {f.split(":")[1] for f in compose_policy.check(candidate, {binding})}
        self.assertIn("ACTIVATION_LISTENER", found)
        self.assertNotIn("UNAPPROVED_PORT", found)

    def test_only_the_setup_api_may_expose_its_one_internal_port(self):
        # Flow F2: the management proxy calls it on an internal network. Nothing is published.
        def listening(name, user, mounts, **extra):
            candidate = {"services": {name: dict(service(user, *mounts), **extra)}}
            return {f.split(":")[1] for f in compose_policy.check(candidate, {("127.0.0.1", "8060", "tcp")})}

        own = ((f"{BASE}/requests", False), (f"{BASE}/candidates", False), (f"{BASE}/results", True))
        self.assertEqual(set(), listening("setup-api", "8060:8060", own, expose=["8060"]))
        for extra in ({"expose": ["8060", "22"]}, {"expose": ["9000"]},
                      {"expose": ["8060"], "ports": [{"host_ip": "127.0.0.1", "published": "8060"}]}):
            with self.subTest(extra=extra):
                self.assertIn("ACTIVATION_LISTENER", listening("setup-api", "8060:8060", own, **extra))
        self.assertIn("ACTIVATION_LISTENER", listening("management", "101:101", own, expose=["8060"]))


class HostFiles(unittest.TestCase):
    def read(self, name):
        return (ROOT / "deploy/debian" / name).read_text()

    def test_only_the_setup_identity_owns_the_inbound_folders(self):
        rows = {line.split()[1]: line.split()[2:5] for line in self.read("tmpfiles.d/openwaf-activation.conf").splitlines()
                if line.startswith("d ")}
        self.assertEqual(["0755", "root", "root"], rows[BASE])
        self.assertEqual(["0700", "8060", "8060"], rows[f"{BASE}/requests"])
        self.assertEqual(["0700", "8060", "8060"], rows[f"{BASE}/candidates"])
        self.assertEqual(["0755", "root", "root"], rows[f"{BASE}/results"])
        self.assertEqual(["0700", "root", "root"], rows["/var/lib/openwaf-activation"])

    def test_units_run_on_a_request_and_after_boot(self):
        path = self.read("systemd/openwaf-activation.path")
        self.assertIn(f"PathExistsGlob={BASE}/requests/*.json", path)
        unit = self.read("systemd/openwaf-activation.service")
        for part in ("request_service.py", f"--volume {BASE}", "--state /var/lib/openwaf-activation",
                     "--appliance-state /var/lib/openwaf", "After=openwaf-admit.service",
                     "EnvironmentFile=/etc/openwaf/activation-requests.env", "--compose", "Environment=OPENWAF_GID=101"):
            self.assertIn(part, unit)
        self.assertNotIn("ListenStream", unit + path)

    def test_the_published_status_follows_manual_changes(self):
        path = (ROOT / "deploy/debian/systemd/openwaf-activation.path").read_text()
        self.assertIn("PathChanged=/var/lib/openwaf/activation.json", path)

    def test_a_burst_of_requests_cannot_disable_the_service(self):
        # Seen on the test VM: the default limit is five starts in ten seconds.
        self.assertIn("StartLimitIntervalSec=0", self.read("systemd/openwaf-activation.service").split("[Service]")[0])


if __name__ == "__main__":
    unittest.main()
