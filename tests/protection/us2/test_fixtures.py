"""The static fixtures of tests/protection/fixtures (T002, T003).

`expected.json` states each outcome independently of the validator. Reason codes
come from the shared contracts or from the real validator; a wrong origin
identity can only be observed on a running gateway.
"""
import json
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig"))
from rig import MARKER, ROOT, Material, Rig  # noqa: E402

import activate  # noqa: E402
import contracts  # noqa: E402

FIXTURES = ROOT / "tests/protection/fixtures"
JSON = {"Content-Type": "application/json"}


def load(name):
    return json.loads((FIXTURES / name).read_text())


def cases(kind):
    return [c for c in load("expected.json")["cases"] if c["kind"] == kind]


def build(material):
    spec = load("valid/bundle.json")
    return material.policy(spec["policy"], spec["revision"], marker=spec["testMarker"], mode=spec["mode"])


class Static(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.material = Material()
        cls.addClassCleanup(cls.material.close)
        cls.bundle = build(cls.material)

    def validate(self, document, active):
        """The real validator against a state whose active revision is `active`."""
        state = self.material.dir / f"state-{time.monotonic_ns()}"
        if active != "none":
            base = {**load("valid/site.json"), "revision": active}
            self.assertEqual(self.run_validator(state, base)["result"], "accepted")
        return self.run_validator(state, document)

    def run_validator(self, state, document):
        return activate.activate(state, document, [self.bundle], self.material.secrets, self.material.pub,
                                 compose=None, allow_test_rules=True)

    def test_every_fixture_has_an_expectation(self):
        listed = {c["file"] for c in load("expected.json")["cases"]}
        listed |= {"valid/bundle.json", "valid/account.json", "expected.json"}
        self.assertEqual({p.relative_to(FIXTURES).as_posix() for p in FIXTURES.rglob("*.json")}, listed)

    def test_site_revisions(self):
        for case in cases("site"):
            with self.subTest(case["file"]):
                document = load(case["file"])
                self.assertEqual(contracts.check("site", document, {"activeRevision": case["activeRevision"]}),
                                 case["contract"])
                result = self.validate(document, case["activeRevision"])
                self.assertEqual(result["result"], "rejected" if case["expect"] else "accepted", result)
                for reason in case["expect"]:
                    self.assertIn(reason, result["reasons"])

    def test_receipt_records(self):
        for case in cases("receipts"):
            with self.subTest(case["file"]):
                found = [code for record in load(case["file"])["results"]
                         for code in contracts.check("verification-result", record, {})]
                self.assertEqual(found, case["expect"])

    def test_positive_receipts_are_separate_records_of_allow_deny_allow(self):
        document = load("valid/receipts.json")
        self.assertEqual([r["expected"] for r in document["results"]], ["allow", "deny", "allow"])
        for result in document["results"]:
            ident = result["requestId"]
            records = {name: [r for r in document[name] if r["requestId"] == ident]
                       for name in ("client", "gateway", "origin")}
            self.assertEqual(len(records["client"]), 1)
            self.assertEqual(len(records["gateway"]), 1)
            self.assertEqual(len(records["origin"]), result["originReceipts"])
            self.assertEqual(records["gateway"][0]["dispatched"], result["dispatched"])

    def test_the_test_account_matches_the_synthetic_origin(self):
        source = (ROOT / "tests/protection/rig/origin.py").read_text()
        accounts = load("valid/account.json")["accounts"]
        self.assertIn("user", {a["role"] for a in accounts})
        for account in accounts:
            self.assertIn(f'"Bearer {account["token"]}": "{account["role"]}"', source)


class Live(unittest.TestCase):
    """Fixtures whose outcome only a running gateway and origin can show."""

    @classmethod
    def setUpClass(cls):
        cls.rig = Rig("fixtures")
        cls.addClassCleanup(cls.rig.stop)
        cls.bundle = build(cls.rig)
        cls.site = load("valid/site.json")
        assert cls.rig.activate(cls.site["sites"], [cls.bundle], cls.site["revision"],
                                expected="none")["result"] == "accepted"
        cls.rig.start()

    def test_allow_deny_allow_matches_the_receipt_fixture(self):
        document = load("valid/receipts.json")
        token = load("valid/account.json")["accounts"][0]["token"]
        for result in document["results"]:
            client, = [r for r in document["client"] if r["requestId"] == result["requestId"]]
            headers = {**JSON, "Authorization": f"Bearer {token}",
                       **(MARKER if result["expected"] == "deny" else {})}
            status, response, _, case = self.rig.request(client["path"], method=client["method"], body="{}",
                                                         headers=headers)
            self.assertEqual(status, client["status"])
            record = self.rig.last_dispatch(response)
            self.assertEqual(record["upstream"] != "", result["dispatched"])
            self.assertEqual(len(self.rig.receipts(case)), result["originReceipts"])
            if result["ruleId"]:
                self.assertIn(result["ruleId"], self.rig.rules(response["X-Request-Id"]))

    def test_a_wrong_upstream_identity_reaches_no_origin(self):
        for case in cases("live"):
            document = load(case["file"])
            self.assertEqual(self.rig.activate(document["sites"], [self.bundle], document["revision"])["result"],
                             "accepted")
            try:
                status, _, _, ident = self.rig.request("/")
                self.assertEqual(status, case["status"])
                self.assertEqual(self.rig.receipts(ident) + self.rig.receipts(ident, "origin-b"), [])
                other = self.rig.request("/", "site-b")
                self.assertEqual(other[0], 200)          # the route and origin were live
            finally:
                self.rig.activate(self.site["sites"], [self.bundle], f"restore-{time.monotonic_ns()}")


if __name__ == "__main__":
    unittest.main()
