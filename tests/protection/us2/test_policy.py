"""US2: enforce and change a policy safely.

FR-002-05..08; WAF-01 (synthetic origin), WAF-02, WAF-03, WAF-04, WAF-06,
WAF-07, SITE-01, RES-01. The marker rule proves the enforcement path only.
"""
import json
import shutil
import sys
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig"))
from rig import MARKER, ROOT, Material, Rig  # noqa: E402

import activate  # noqa: E402
import contracts  # noqa: E402

JSON = {"Content-Type": "application/json"}


def stamp(delta):
    return (datetime.now(timezone.utc) + delta).strftime("%Y-%m-%dT%H:%M:%SZ")


class Refusals(unittest.TestCase):
    """Candidates the validator must refuse. No gateway is running."""

    @classmethod
    def setUpClass(cls):
        cls.material = Material()
        cls.addClassCleanup(cls.material.close)

    def validate(self, sites=None, bundles=None, **options):
        m = self.material
        document = {"schemaVersion": "1.0.0", "revision": "r1", "expectedActiveRevision": "none",
                    "sites": sites or [m.site("site-a")]}
        state = m.dir / f"state-{time.monotonic_ns()}"
        options.setdefault("allow_test_rules", True)
        result = activate.activate(state, document, bundles or [m.policy()], m.secrets, m.pub,
                                   compose=None, **options)
        self.assertEqual(contracts.check("policy-validation", result, {}), [])
        if result["result"] == "rejected":
            self.assertEqual(activate.active(state)["revision"], "none")
        return result

    def refused(self, reason, **kwargs):
        result = self.validate(**kwargs)
        self.assertEqual(result["result"], "rejected", result)
        self.assertTrue(any(r.startswith(reason) for r in result["reasons"]), result["reasons"])

    def edit(self, folder, name, old, new, resign=False):
        path = folder / name
        text = path.read_text()
        self.assertIn(old, text)
        path.write_text(text.replace(old, new))
        if resign:
            import bundle
            bundle.refresh(folder, self.material.key)

    def test_the_positive_control_is_accepted(self):
        self.assertEqual(self.validate()["result"], "accepted")

    def test_signature(self):
        folder = self.material.policy()
        self.edit(folder, "policy.json", "fixture-approver", "someone-else")
        self.refused("SIGNATURE", bundles=[folder])
        folder = self.material.policy()
        (folder / "policy.sig").unlink()
        self.refused("SIGNATURE", bundles=[folder])

    def test_rules_missing_altered_or_disabling(self):
        folder = self.material.policy()
        (folder / "rules/baseline.conf").unlink()
        self.refused("RULE_FILE", bundles=[folder])
        folder = self.material.policy()
        self.edit(folder, "rules/synthetic-marker.conf", "synthetic-deny", "something-else")
        self.refused("RULE_DIGEST", bundles=[folder])
        folder = self.material.policy()
        self.edit(folder, "rules/synthetic-marker.conf", "SecRule REQUEST",
                  "SecRuleEngine Off\nSecRule REQUEST", resign=True)
        self.refused("FORBIDDEN_DIRECTIVE", bundles=[folder])

    def test_a_misspelt_operator_is_caught_by_behaviour(self):
        folder = self.material.policy()
        self.edit(folder, "rules/synthetic-marker.conf", "@streq", "@nosuchoperator", resign=True)
        self.refused("PROBE", bundles=[folder])

    def test_syntax(self):
        folder = self.material.policy()
        self.edit(folder, "rules/synthetic-marker.conf", "deny,", "nosuchaction,deny,", resign=True)
        self.refused("SYNTAX", bundles=[folder])

    def test_a_blocking_rule_without_a_probe(self):
        folder = self.material.policy()
        probes = json.loads((folder / "probes.json").read_text())
        probes["probes"] = [p for p in probes["probes"] if p.get("ruleId") != 100001]
        (folder / "probes.json").write_text(json.dumps(probes))
        import bundle
        bundle.refresh(folder, self.material.key)
        self.refused("UNPROBED_RULE", bundles=[folder])

    def test_detection_mode_is_not_commissioned(self):
        self.refused("DETECTION_MODE", bundles=[self.material.policy(mode="detect")])

    def test_marker_rules_are_refused_outside_a_test(self):
        self.refused("TEST_RULE", allow_test_rules=False)

    def test_exception_scope_and_expiry(self):
        base = {"site": "site-a", "route": "/upload", "ruleId": 942100, "reason": "synthetic",
                "approver": "fixture-approver", "expiresAt": stamp(timedelta(days=1))}
        for reason, change in (("EXCEPTION_EXPIRED", {"expiresAt": "2020-01-01T00:00:00Z"}),
                               ("EXCEPTION_SCOPE", {"site": "site-z"}),
                               ("UNSAFE_VALUE", {"route": '/x" "id:1'})):
            with self.subTest(reason):
                self.refused(reason, bundles=[self.material.policy(exceptions=[{**base, **change}])])

    def test_site_definitions(self):
        m = self.material
        site = m.site("site-a")
        self.refused("DUPLICATE_HOSTNAME", sites=[site, {**site, "id": "site-b"}])
        self.refused("UNKNOWN_POLICY", sites=[{**site, "policyRef": "absent"}])
        self.refused("UNSAFE_VALUE", sites=[{**site, "hostname": "a.example.test;return 200"}])
        self.refused("UNSAFE_VALUE", sites=[{**site, "trustedProxies": ["0.0.0.0/0"]}])
        self.refused("SECRET", sites=[{**site, "certificateRef": "secret:tls/../../sign"}])
        self.refused("SECRET", sites=[{**site, "certificateRef": "secret:tls/absent"}])

    def signed_limits(self, limits):
        """A bundle whose signed settings.json carries `limits`, re-signed after the edit."""
        import bundle
        folder = self.material.policy()
        settings = json.loads((folder / "settings.json").read_text())
        settings["limits"] = limits
        (folder / "settings.json").write_text(json.dumps(settings) + "\n")
        bundle.refresh(folder, self.material.key)
        return folder

    def test_signed_limits_refuse_a_site_above_a_maximum(self):
        # Synthetic budgets. The owner sets the real values; these only prove the refusal.
        limits = {"defaults": {"bodyBytes": 16384, "connectSeconds": 2, "readSeconds": 5},
                  "maximums": {"bodyBytes": 32768, "connectSeconds": 5, "readSeconds": 10}}
        policy = self.signed_limits(limits)
        site = self.material.site("site-a")
        above = {"bodyBytes": 32769, "connectSeconds": 2, "readSeconds": 5}, \
                {"bodyBytes": 16384, "connectSeconds": 6, "readSeconds": 5}, \
                {"bodyBytes": 16384, "connectSeconds": 2, "readSeconds": 11}
        for values in above:
            with self.subTest(values=values):
                result = self.validate(sites=[{**site, "limits": values}], bundles=[policy])
                self.assertEqual(result["result"], "rejected", result)
                self.assertTrue(any(r.startswith("LIMIT_ABOVE_MAXIMUM:site-a") for r in result["reasons"]),
                                result["reasons"])
        at_maximum = {"bodyBytes": 32768, "connectSeconds": 5, "readSeconds": 10}
        self.assertEqual(self.validate(sites=[{**site, "limits": at_maximum}], bundles=[policy])["result"],
                         "accepted")

    def test_signed_limits_must_be_well_formed(self):
        full = {"bodyBytes": 1, "connectSeconds": 1, "readSeconds": 1}
        for limits in ({"defaults": full},
                       {"maximums": full},
                       {"defaults": {**full, "bodyBytes": 2}, "maximums": full},
                       {"defaults": full, "maximums": {**full, "extra": 1}}):
            with self.subTest(limits=limits):
                self.refused("LIMITS", bundles=[self.signed_limits(limits)])

    def test_signed_limits_cannot_be_raised_after_signing(self):
        limits = {"defaults": {"bodyBytes": 1024, "connectSeconds": 1, "readSeconds": 1},
                  "maximums": {"bodyBytes": 2048, "connectSeconds": 2, "readSeconds": 2}}
        folder = self.signed_limits(limits)
        self.edit(folder, "settings.json", '"bodyBytes": 2048', '"bodyBytes": 65536')
        self.refused("SIGNATURE", bundles=[folder])

    def test_expired_and_untrusted_certificates(self):
        m = Material()
        self.addCleanup(m.close)
        m.issue(m.secrets / "tls/site-a", "a.example.test", days="0")
        time.sleep(1)
        document = {"schemaVersion": "1.0.0", "revision": "r1", "expectedActiveRevision": "none",
                    "sites": [m.site("site-a")]}
        result = activate.activate(m.dir / "state", document, [m.policy()], m.secrets, m.pub, compose=None,
                                   allow_test_rules=True)
        self.assertIn("CERTIFICATE", " ".join(result["reasons"]))


class Enforcement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rig = Rig("us2")
        cls.addClassCleanup(cls.rig.stop)
        cls.bundle = cls.rig.policy()
        assert cls.rig.activate(cls.sites(), [cls.bundle], "r1", expected="none")["result"] == "accepted"
        cls.rig.start()

    @classmethod
    def sites(cls, **changes):
        return [cls.rig.site("site-a", **changes), cls.rig.site("site-b")]

    def setUp(self):
        self.assertEqual(self.rig.activate(self.sites(), [self.bundle], f"base-{time.monotonic_ns()}")["result"],
                         "accepted")

    def reset(self):
        status, _, body, _ = self.rig.request("/reset", method="POST", body="{}", headers=JSON,
                                              port=self.rig.port("origin-a"), sni="origin-a.example.test",
                                              site="origin-a.example.test")
        return json.loads(body)

    def goat(self, method="GET", marker=False, path_direct=False):
        extra = {"port": self.rig.port("origin-a"), "sni": "origin-a.example.test",
                 "site": "origin-a.example.test"} if path_direct else {}
        status, headers, body, case = self.rig.request(
            "/goat", method=method, body="{}" if method == "POST" else None,
            headers={**JSON, **(MARKER if marker else {})}, **extra)
        return status, headers, body, case

    def denied(self, response, rule, origin="origin-a"):
        status, headers, _, case = response
        self.assertEqual(status, 403)
        record = self.rig.last_dispatch(headers)
        self.assertEqual(record["upstream"], "")
        self.assertIn(rule, self.rig.rules(headers["X-Request-Id"]))
        self.assertEqual(self.rig.receipts(case, origin), [])

    def allowed(self, response, origin="origin-a"):
        status, headers, _, case = response
        self.assertEqual(status, 200)
        self.assertNotEqual(self.rig.last_dispatch(headers)["upstream"], "")
        self.assertEqual(len(self.rig.receipts(case, origin)), 1)

    def test_waf_01_eight_steps_against_the_synthetic_origin(self):
        read = lambda **k: json.loads(self.goat(**k)[2])
        self.assertEqual(read(), read(path_direct=True))                       # 1
        self.assertEqual(self.rig.ready()["mode"], "enforce")
        self.assertEqual(self.reset()["state"], "Alive")                       # 2
        self.assertEqual(json.loads(self.goat("POST", marker=True, path_direct=True)[2])["state"], "Eaten")
        self.reset()                                                           # 3
        self.allowed(self.goat("POST"))
        self.assertEqual(read()["state"], "Eaten")
        before = self.reset()                                                  # 4
        self.assertEqual(read(), before)
        self.denied(self.goat("POST", marker=True), 100001)                    # 5
        self.assertEqual(read(), before)
        self.allowed(self.goat("POST"))                                        # 6
        self.assertEqual(read()["state"], "Eaten")
        self.assertEqual(self.reset()["state"], "Alive")                       # 7

    def test_shipped_crs_rules_deny_before_dispatch(self):
        for path, rule in (("/items?id=1%27%20OR%20%271%27=%271", 942100),
                           ("/items?q=%3Cscript%3Ealert(1)%3C/script%3E", 941100)):
            self.denied(self.rig.request(path), rule)

    def test_xml_attribute_values_are_inspected(self):
        """GHSA-6jp8-c2w2-x7wr: CRS 4.25 LTS leaves this off unless the policy opts in."""
        payload = "1' OR '1'='1"
        for kind in ("application/xml", "text/xml", "application/soap+xml"):
            for body in (f'<r><a>{payload}</a></r>', f'<r><a x="{payload}"/></r>',
                         '<r a="&lt;script&gt;alert(1)&lt;/script&gt;"/>'):
                with self.subTest(kind=kind, body=body):
                    status, headers, _, case = self.rig.request("/items", method="POST", body=body,
                                                                headers={"Content-Type": kind})
                    self.assertEqual(status, 403)
                    self.assertEqual(self.rig.last_dispatch(headers)["upstream"], "")
                    self.assertEqual(self.rig.receipts(case), [])
            self.allowed(self.rig.request("/items", method="POST", body='<r a="O&apos;Brien">goat</r>',
                                          headers={"Content-Type": kind}))

    def test_a_refused_candidate_leaves_the_active_policy(self):
        before = self.rig.ready()
        broken = self.rig.dir / "broken"
        shutil.copytree(self.bundle, broken, dirs_exist_ok=True)
        (broken / "policy.sig").write_bytes(b"0" * 64)
        result = self.rig.activate(self.sites(), [broken], "r-broken")
        self.assertEqual(result["result"], "rejected")
        self.assertEqual(result["effectiveDigest"], result["expectedActiveDigest"])
        self.assertEqual(self.rig.ready(), before)
        self.denied(self.goat("POST", marker=True), 100001)

    def test_a_stale_edit_is_refused(self):
        stale = self.rig.ready()["revision"]
        self.assertEqual(self.rig.activate(self.sites(), [self.bundle], "r-current")["result"], "accepted")
        result = self.rig.activate(self.sites(body=10), [self.bundle], "r-stale", expected=stale)
        self.assertEqual(result["result"], "rejected")
        self.assertIn("STALE_REVISION", result["reasons"])
        self.assertEqual(self.rig.ready()["revision"], "r-current")
        self.allowed(self.rig.request("/items", method="POST", body='{"name":"longer than ten"}', headers=JSON))

    def test_detection_on_a_replica_logs_and_proceeds(self):
        detect = self.rig.policy(revision="p-detect", mode="detect")
        result = self.rig.activate(self.sites(), [detect], "r-detect", allow_detection=True)
        self.assertEqual(result["result"], "accepted")
        self.assertEqual(self.rig.ready()["mode"], "detect")
        status, headers, _, case = self.goat("POST", marker=True)
        self.assertEqual(status, 200)
        self.assertIn(100001, self.rig.rules(headers["X-Request-Id"]))
        self.assertEqual(len(self.rig.receipts(case)), 1)
        self.assertEqual(self.rig.activate(self.sites(), [self.bundle], "r-enforce")["result"], "accepted")
        self.denied(self.goat("POST", marker=True), 100001)

    def test_an_exception_is_scoped_and_expires(self):
        exception = {"site": "site-a", "route": "/goat", "ruleId": 100001, "reason": "synthetic",
                     "approver": "fixture-approver", "expiresAt": stamp(timedelta(seconds=75))}
        scoped = self.rig.policy(revision="p-exception", exceptions=[exception])
        self.assertEqual(self.rig.activate(self.sites(), [scoped], "r-exception")["result"], "accepted")
        self.allowed(self.goat("POST", marker=True))
        self.denied(self.rig.request("/items", headers=MARKER), 100001)          # other route
        self.denied(self.rig.request("/goat", "site-b", headers=MARKER), 100001, "origin-b")  # other site
        until = datetime.strptime(exception["expiresAt"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        time.sleep(max(0, (until - datetime.now(timezone.utc)).total_seconds()) + 2)
        self.denied(self.goat("POST", marker=True), 100001)                      # no reload happened
        self.allowed(self.goat("POST"))

    def test_body_limits_and_parsing(self):
        self.assertEqual(self.rig.activate(self.sites(body=2048), [self.bundle], "r-body")["result"], "accepted")
        document = lambda size: json.dumps({"d": "a" * (size - 9)}).encode()
        self.allowed(self.rig.request("/items", method="POST", body=document(2048), headers=JSON))
        for body, status in ((document(2049), 413), (b'{"name": "unterminated', 400)):
            got, _, _, case = self.rig.request("/items", method="POST", body=body, headers=JSON)
            self.assertEqual(got, status)
            self.assertEqual(self.rig.receipts(case), [])
        chunked = lambda: iter([b'{"d":"', b"a" * 4096, b'"}'])
        got, _, _, case = self.rig.request("/items", method="POST", body=chunked(), headers=JSON)
        self.assertEqual(got, 413)
        self.assertEqual(self.rig.receipts(case), [])

    def test_a_rate_limit_is_per_client(self):
        proxies = ["10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"]
        limited = self.rig.policy(revision="p-rate", rate={"perSecond": 1, "burst": 2})
        sites = self.sites(proxies=proxies)
        self.assertEqual(self.rig.activate(sites, [limited], "r-rate")["result"], "accepted")
        ask = lambda client: self.rig.request("/", headers={"X-Forwarded-For": client})
        statuses = [ask("203.0.113.1")[0] for _ in range(6)]
        self.assertEqual(statuses[0], 200)
        self.assertIn(429, statuses)
        self.assertEqual(ask("203.0.113.2")[0], 200)
        time.sleep(4)
        self.assertEqual(ask("203.0.113.1")[0], 200)

    def test_without_the_gateway_nothing_reaches_the_origin(self):
        port = self.rig.url_port
        self.rig.compose("stop", "--timeout", "1", "gateway")
        try:
            with self.assertRaises(OSError):
                self.rig.request("/goat", port=port)
        finally:
            self.rig.compose("start", "gateway")
            self.rig.url_port = self.rig.port("gateway")
            self.rig.wait_ready()
        self.denied(self.goat("POST", marker=True), 100001)
        self.allowed(self.goat("POST"))

    def test_a_restart_with_an_unloadable_release_serves_nothing(self):
        current = (self.rig.state / "current").resolve()
        conf = current / "site-a.modsec.conf"
        good = conf.read_text()
        conf.write_text(good + "SecRuleEngin On\n")
        try:
            self.rig.compose("restart", "--timeout", "1", "gateway")
            time.sleep(3)
            self.assertIsNone(self.rig.ready())
        finally:
            conf.write_text(good)
            self.rig.compose("up", "-d")
            self.rig.compose("restart", "--timeout", "1", "gateway")
            self.rig.url_port = self.rig.port("gateway")
            self.rig.wait_ready()

    def test_a_failed_reload_restores_the_previous_release(self):
        before = self.rig.ready()
        document = {"schemaVersion": "1.0.0", "revision": "r-noreload",
                    "expectedActiveRevision": before["revision"], "sites": self.sites(body=4096)}
        absent = ["-p", "openwaf-002-absent", *self.rig.files[2:]]
        result = activate.activate(self.rig.state, document, [self.bundle], self.rig.secrets, self.rig.pub,
                                   compose=absent, allow_test_rules=True)
        self.assertEqual(result["result"], "rejected")
        self.assertEqual(result["effectiveDigest"], result["expectedActiveDigest"])
        self.assertEqual(activate.active(self.rig.state)["revision"], before["revision"])
        self.assertEqual(self.rig.ready(), before)

    def test_credentials_and_bodies_stay_out_of_gateway_logs(self):
        status, _, _, _ = self.rig.request(
            "/items", method="POST", body='{"password":"synthetic-body-secret"}',
            headers={**JSON, **MARKER, "Authorization": "Bearer synthetic-header-secret",
                     "Cookie": "session=synthetic-cookie-secret"})
        self.assertEqual(status, 403)
        logs = self.rig.compose("logs", "gateway").stdout + "\n".join(self.rig.audit_lines())
        for secret in ("synthetic-body-secret", "synthetic-header-secret", "synthetic-cookie-secret"):
            self.assertNotIn(secret, logs)

    def test_the_fragment_passes_the_appliance_composition_policy(self):
        sys.path.insert(0, str(ROOT / "deploy/appliance"))
        import compose_policy
        from rig import run
        rendered = run("docker", "compose", "-f", str(ROOT / "deploy/gateway/compose.yaml"), "config",
                       "--format", "json", env={**self.rig.env, "OPENWAF_STATE": "/srv/openwaf/gateway",
                                                "OPENWAF_UPSTREAM_RULES": "/srv/openwaf/upstream",
                                                "OPENWAF_PUBLIC_IP": "192.0.2.10"})
        approved = {("192.0.2.10", "443", "tcp")}
        self.assertEqual(compose_policy.check(json.loads(rendered.stdout), approved), [])


if __name__ == "__main__":
    unittest.main()
