"""US2: restrict traffic and keep enforcement through restart.

FR-001-04, FR-001-05, FR-001-06; NET-01, NET-02, RES-03, NET-05, HOST-03.
These judge the rendered rules and the activation logic. Packet behaviour is
observed on the test VM (tests/appliance/host/).
"""
import copy
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
for folder in ("deploy/appliance/network", "deploy/appliance/activation"):
    sys.path.insert(0, str(ROOT / folder))

import activate  # noqa: E402
import render  # noqa: E402

CONFIG = {
    "publicInterface": "wan0", "managementInterface": "mgmt0", "bridgePrefix": "owaf",
    "families": {
        "ipv4": {"serviceAddress": "192.0.2.10", "managementAddress": "198.51.100.10",
                 "adminSources": ["198.51.100.20/32"],
                 "origins": [{"address": "203.0.113.30", "port": 8443}],
                 "egress": [{"purpose": "resolver", "address": "203.0.113.53", "port": 53, "protocol": "udp"}]},
        "ipv6": None,
    },
    "redirectPort80": False, "approvedRevision": "revision-a",
}


def rules(config=CONFIG, family="ipv4"):
    return render.render(config)[family].splitlines()


class Matrix(unittest.TestCase):
    def test_every_chain_ends_closed(self):
        for family in ("ipv4", "ipv6"):
            lines = rules(family=family)
            for chain in ("OPENWAF-INPUT", "OPENWAF-FORWARD"):
                own = [l for l in lines if l.startswith(f"-A {chain} ")]
                self.assertEqual(own[-1], f"-A {chain} -j DROP", (family, chain))

    def test_docker_chains_are_never_flushed(self):
        text = render.render(CONFIG)["ipv4"]
        for name in (":DOCKER ", ":FORWARD ", ":INPUT ", "-F DOCKER-ISOLATION"):
            self.assertNotIn(name, text)

    def test_service_is_reachable_only_through_the_admission_gate(self):
        lines = rules()
        service = [l for l in lines if "--ctorigdstport 443" in l and "192.0.2.10" in l]
        self.assertEqual(len(service), 1)
        self.assertTrue(service[0].endswith("-j OPENWAF-ADMIT"))
        self.assertFalse([l for l in lines if l.startswith("-A OPENWAF-ADMIT")], "gate must start closed")

    def test_management_is_limited_to_admin_sources_on_its_interface(self):
        managed = [l for l in rules() if "198.51.100.10" in l and "ACCEPT" in l]
        self.assertTrue(managed)
        for line in managed:
            self.assertIn("-i mgmt0", line)
            self.assertIn("-s 198.51.100.20/32", line)

    def test_a_dedicated_jump_host_path_replaces_web_admin_ssh(self):
        config = copy.deepcopy(CONFIG)
        config["families"]["ipv4"]["jumpHosts"] = [
            {"interface": "jump0", "source": "10.9.0.2/32", "address": "10.9.0.1"}]
        ssh = [l for l in rules(config) if "--dport 22 " in l]
        self.assertEqual(ssh, ["-A OPENWAF-INPUT -s 10.9.0.2/32 -d 10.9.0.1/32 -i jump0 -p tcp -m tcp --dport 22 -j ACCEPT"])
        self.assertEqual(activate.unexpected_listeners(config, "tcp LISTEN 0 1 10.9.0.1:22 0.0.0.0:*\n"
                                                       "tcp LISTEN 0 1 198.51.100.10:22 0.0.0.0:*\n"),
                         ["198.51.100.10:22"])
        config["families"]["ipv4"]["jumpHosts"][0]["source"] = "0.0.0.0/0"
        with self.assertRaises(render.Refused):
            render.render(config)

    def test_containers_reach_only_declared_destinations(self):
        self.assertEqual(sorted(l.split(" -d ")[1].split("/")[0] for l in rules() if " -d " in l and " -i owaf+ " in l),
                         ["203.0.113.30", "203.0.113.53"])

    def test_disabled_family_accepts_nothing_new(self):
        accepted = [l for l in rules(family="ipv6") if l.endswith("-j ACCEPT")]
        self.assertTrue(all("-i lo " in l or "-o lo " in l or "ESTABLISHED" in l for l in accepted), accepted)

    def test_port_80_is_closed_unless_approved(self):
        self.assertFalse([l for l in rules() if "--ctorigdstport 80 " in l])
        opened = {**CONFIG, "redirectPort80": True}
        self.assertTrue([l for l in rules(opened) if "--ctorigdstport 80 " in l and l.endswith("OPENWAF-ADMIT")])

    def test_invalid_or_unbound_configuration_is_refused(self):
        def broken(change):
            config = copy.deepcopy(CONFIG)
            change(config)
            return config
        v4 = lambda c: c["families"]["ipv4"]
        for change in (
            lambda c: v4(c).update(serviceAddress="0.0.0.0"),
            lambda c: v4(c).update(managementAddress="192.0.2.10"),
            lambda c: v4(c).update(adminSources=[]),
            lambda c: v4(c).update(adminSources=["0.0.0.0/0"]),
            lambda c: v4(c).update(serviceAddress="2001:db8::1"),
            lambda c: c.update(publicInterface="mgmt0; reboot"),
            lambda c: c.update(comparisonPath={"source": "trex"}),
            lambda c: c["families"].pop("ipv6"),
        ):
            with self.assertRaises(render.Refused):
                render.render(broken(change))


class FakeHost:
    """Stands in for the kernel and the protection readiness probe."""

    def __init__(self):
        self.gate, self.ready, self.drift, self.listeners, self.loaded = False, True, [], [], None
        self.fail_open = False

    def load(self, rules_by_family):
        self.loaded, self.gate = rules_by_family, False

    def differences(self, rules_by_family):
        return self.drift if self.loaded == rules_by_family else ["rules not loaded"]

    def unexpected_listeners(self, config):
        return self.listeners

    def readiness(self, revision):
        return self.ready

    def set_gate(self, config, open_):
        if open_ and self.fail_open:
            raise OSError("cannot write rule")
        self.gate = open_


class Activation(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.host = FakeHost()
        # Every admission keeps an unblocked inventory snapshot, as the host does (T021).
        snapshot = lambda revision: {"revision": revision, "blocked": [],  # noqa: E731
                                     "live": {"components": []}, "recovery": {"components": []}}
        self.control = activate.Controller(Path(self.folder.name), self.host, snapshot=snapshot)

    def config(self, revision, **changes):
        return {**CONFIG, "approvedRevision": revision, **changes}

    def admit(self, revision, expected):
        self.control.stage(self.config(revision), expected)
        return self.control.activate()

    def test_first_stage_closes_published_routes_before_anything_starts(self):
        self.control.stage(self.config("revision-a"), None)
        self.assertEqual((self.host.loaded, self.host.gate), (render.render(self.config("revision-a")), False))

    def test_staging_a_change_leaves_the_admitted_rules_alone(self):
        self.admit("revision-a", None)
        self.control.stage(self.config("revision-b"), "revision-a")
        self.assertTrue(self.host.gate)

    def test_admits_only_after_readiness(self):
        self.assertEqual(self.admit("revision-a", None)["state"], "admitted")
        self.assertTrue(self.host.gate)

    def test_each_failed_observation_keeps_the_route_closed(self):
        for attribute, value in (("ready", False), ("drift", ["extra ACCEPT"]),
                                 ("listeners", ["0.0.0.0:9090"]), ("fail_open", True)):
            with self.subTest(attribute):
                self.setUp()
                setattr(self.host, attribute, value)
                result = self.admit("revision-a", None)
                self.assertEqual((result["state"], self.host.gate), ("isolated", False))
                self.assertTrue(result["reasons"])

    def test_stale_expected_revision_changes_nothing(self):
        self.admit("revision-a", None)
        with self.assertRaises(activate.Stale):
            self.control.stage(self.config("revision-c"), "revision-b")
        self.assertEqual(self.control.inspect()["active"], "revision-a")
        self.assertTrue(self.host.gate)

    def test_restart_starts_closed_and_readmits_only_on_fresh_evidence(self):
        self.admit("revision-a", None)
        self.host.ready = False
        self.assertEqual(self.control.boot()["state"], "isolated")
        self.assertFalse(self.host.gate)
        self.host.ready = True
        self.assertEqual(self.control.boot()["state"], "admitted")

    def test_failed_change_can_revert_to_the_eligible_predecessor(self):
        self.admit("revision-a", None)
        self.host.ready = False
        self.assertEqual(self.admit("revision-b", "revision-a")["state"], "isolated")
        self.host.ready = True
        self.assertEqual(self.control.revert(eligible=["revision-a"])["active"], "revision-a")
        self.assertTrue(self.host.gate)

    def test_ineligible_predecessor_is_not_restored(self):
        self.admit("revision-a", None)
        self.admit("revision-b", "revision-a")
        result = self.control.revert(eligible=[])
        self.assertEqual((result["state"], self.host.gate), ("isolated", False))

    def test_drift_after_admission_closes_the_route(self):
        self.admit("revision-a", None)
        self.host.drift = ["ip6tables ACCEPT restored"]
        self.assertEqual(self.control.assess("2026-12-22T00:00:00Z")["state"], "isolated")
        self.assertFalse(self.host.gate)

    def test_missed_assessment_is_stale_not_passing(self):
        self.admit("revision-a", None)
        self.control.assess("2026-12-22T00:00:00Z")
        self.assertFalse(self.control.inspect("2026-12-22T23:00:00Z")["assessmentStale"])
        self.assertTrue(self.control.inspect("2026-12-24T00:00:00Z")["assessmentStale"])

    def test_change_schedules_an_assessment(self):
        self.admit("revision-a", None)
        self.assertTrue(self.control.inspect("2026-12-22T00:00:00Z")["assessmentStale"])

    def test_stale_advisories_are_reported_without_blocking(self):
        self.admit("revision-a", None)
        report = self.control.inspect("2026-12-22T00:00:00Z", advisoriesAt="2026-12-20T00:00:00Z")
        self.assertEqual((report["advisoriesStale"], report["state"]), (True, "admitted"))
        self.assertTrue(self.control.inspect("2026-12-22T00:00:00Z", advisoriesAt=None)["advisoriesStale"])


class Effective(unittest.TestCase):
    """Comparing what the kernel reports with what was rendered."""

    def test_extra_and_missing_rules_are_differences(self):
        wanted = render.render(CONFIG)["ipv4"]
        saved = "\n".join(l for l in wanted.splitlines() if l.startswith("-A "))
        jumps = ("-A INPUT -j OPENWAF-INPUT\n-A DOCKER-USER -j OPENWAF-FORWARD\n"
                 "-A OUTPUT -j OPENWAF-OUTPUT\n")
        self.assertEqual(activate.rule_differences(wanted, jumps + saved), [])
        self.assertTrue(activate.rule_differences(wanted, jumps + saved + "\n-A OPENWAF-FORWARD -j ACCEPT"))
        self.assertTrue(activate.rule_differences(wanted, saved), "missing jumps must be noticed")
        self.assertTrue(activate.rule_differences(wanted, "-A INPUT -j ACCEPT\n" + jumps + saved),
                        "an earlier accept must be noticed")

    def test_listeners_outside_the_approved_set(self):
        output = ("tcp LISTEN 0 4096 192.0.2.10:443 0.0.0.0:*\n"
                  "tcp LISTEN 0 4096 127.0.0.1:9000 0.0.0.0:*\n"
                  "tcp LISTEN 0 4096 0.0.0.0:9090 0.0.0.0:*\n"
                  "tcp LISTEN 0 4096 [::]:22 [::]:*\n")
        self.assertEqual(activate.unexpected_listeners(CONFIG, output), ["0.0.0.0:9090", "[::]:22"])


if __name__ == "__main__":
    unittest.main()
