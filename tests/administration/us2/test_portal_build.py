"""US2/US3: projection, guides, publication and recovery copy.

FR-003-04, FR-003-06, FR-003-07; PORT-01, PORT-02 (static part), PORT-06.
Needs Hugo. A missing Hugo is an error, not a skip.
"""
import contextlib
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
FIXTURES = ROOT / "tests/administration/fixtures"
sys.path[:0] = [str(ROOT / "portal"), str(ROOT / "tools")]
import build  # noqa: E402
import contracts  # noqa: E402

META = json.loads((ROOT / "portal/data/components.json").read_text())
EXTENSION = json.loads((FIXTURES / "valid/extension-metadata.json").read_text())


class Publication(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = Path(folder.name) / "site"
        docs = Path(folder.name) / "docs"
        build.copy_tree(ROOT / "docs/administration", docs)
        build.copy_tree(FIXTURES / "valid/guides", docs)
        self.docs = docs
        self.meta = {**META, "extension": EXTENSION}

    def publish(self, name):
        inventory = json.loads((FIXTURES / name).read_text())
        return build.publish(inventory, self.meta, self.docs, self.out, {"extension.openwaf.test"})

    def current(self):
        return json.loads((self.out / "current/data/portal.json").read_text())

    def test_every_managed_component_once_with_guides_that_exist(self):
        self.publish("valid/inventory-release-a.json")
        document = self.current()
        self.assertEqual(contracts.check("portal-entry", document, {}), [])
        self.assertEqual(sorted(e["componentId"] for e in document["entries"]),
                         ["extension", "identity", "management", "portal"])
        for entry in document["entries"]:
            for link in entry["guides"].values():
                self.assertTrue((self.out / "current" / link.strip("/") / "index.html").is_file(), link)

    def test_upgrade_removal_and_rollback_follow_the_inventory(self):
        self.publish("valid/inventory-release-a.json")
        self.publish("valid/inventory-release-b.json")
        self.assertNotIn("extension", json.dumps(self.current()))
        self.assertFalse((self.out / "current/docs/components/extension").exists())
        self.assertNotIn("extension.openwaf.test", (self.out / "current/routes.json").read_text())
        self.publish("valid/inventory-release-c.json")
        self.assertIn("4.39.29", json.dumps(self.current()))
        self.publish("valid/inventory-release-b.json")
        self.assertIn("4.39.28", json.dumps(self.current()))

    def test_a_defective_candidate_keeps_the_prior_publication(self):
        self.publish("valid/inventory-release-a.json")
        before = self.current()
        for name, reason in (("invalid/inventory-duplicate.json", "DUPLICATE_ID"),
                             ("invalid/inventory-missing-guide.json", "MISSING_METADATA"),
                             ("invalid/inventory-secret.json", "SECRET_BEARING")):
            with self.subTest(name), self.assertRaises(build.Rejected) as raised:
                self.publish(name)
            self.assertIn(reason, raised.exception.reasons)
            self.assertEqual(self.current(), before)
            self.assertIn("stale", (self.out / "current/data/status.json").read_text())

    def test_unsafe_destinations_and_missing_guides(self):
        cases = [("UNSAFE_LINK", {"destination": "http://extension.openwaf.test/"}),
                 ("UNSAFE_LINK", {"destination": "https://elsewhere.example.test/"}),
                 ("UNSAFE_LINK", {"destination": "https://extension.openwaf.test/?token=x"}),
                 ("UNSAFE_LINK", {"upstream": "javascript:alert(1)"})]
        for reason, change in cases:
            self.meta["extension"] = {**EXTENSION, **change}
            with self.subTest(change), self.assertRaises(build.Rejected) as raised:
                self.publish("valid/inventory-release-a.json")
            self.assertIn(reason, raised.exception.reasons)
        self.meta["extension"] = EXTENSION
        (self.docs / "components/extension/how-to.md").unlink()
        with self.assertRaises(build.Rejected) as raised:
            self.publish("valid/inventory-release-a.json")
        self.assertIn("MISSING_GUIDE", raised.exception.reasons)

    def test_removed_route_stays_revoked_when_regeneration_fails(self):
        self.publish("valid/inventory-release-a.json")
        build.revoke("extension", self.out)
        self.assertNotIn("extension", json.dumps(self.current()))
        self.assertNotIn("extension.openwaf.test", (self.out / "current/routes.json").read_text())

    def test_a_revocation_outlives_republication_of_an_older_release(self):
        self.publish("valid/inventory-release-a.json")
        build.revoke("extension", self.out)
        self.publish("valid/inventory-release-a.json")
        self.assertNotIn("extension", json.dumps(self.current()))

    def test_a_failed_regeneration_does_not_restore_a_revoked_route(self):
        self.publish("valid/inventory-release-a.json")
        build.revoke("extension", self.out)
        with self.assertRaises(build.Rejected):
            self.publish("invalid/inventory-duplicate.json")
        self.assertNotIn("extension", json.dumps(self.current()))
        self.assertNotIn("extension.openwaf.test", (self.out / "current/routes.json").read_text())

    def test_a_revocation_during_a_build_is_not_undone_by_its_publication(self):
        self.publish("valid/inventory-release-a.json")
        original = build.hugo

        def revoke_then_build(*arguments, **options):
            build.revoke("extension", self.out)
            original(*arguments, **options)

        with mock.patch.object(build, "hugo", revoke_then_build), contextlib.suppress(build.Rejected):
            self.publish("valid/inventory-release-a.json")
        self.assertNotIn("extension", json.dumps(self.current()))
        self.assertNotIn("extension.openwaf.test", (self.out / "current/routes.json").read_text())
        self.assertFalse((self.out / "current/docs/components/extension").exists())

    def test_revocation_leaves_no_link_to_the_withdrawn_guides(self):
        self.publish("valid/inventory-release-a.json")
        build.revoke("extension", self.out)
        for folder in ("docs", "recovery"):
            for page in (self.out / "current" / folder).rglob("*.html"):
                text = page.read_text()
                self.assertNotIn("components/extension", text, str(page.relative_to(self.out)))
                if folder == "recovery":
                    for link in re.findall(r'href="([^"#]+)', text):
                        if not re.match(r"[a-z]+:", link):
                            self.assertTrue((page.parent / link).resolve().is_file(), f"{page.name}: {link}")

    def test_grant_fixtures_get_their_expected_verdicts(self):
        context = {"now": "2026-12-22T00:00:00Z", "revoked": []}
        for name, expected in (("valid/grant-current.json", []), ("valid/grant-role-change.json", []),
                               ("invalid/grant-expired.json", ["EXPIRED"])):
            grant = json.loads((FIXTURES / name).read_text())
            self.assertEqual(contracts.check("access-grant", grant, context), expected, name)
        self.meta["extension"] = json.loads((FIXTURES / "invalid/extension-unsafe-link.json").read_text())
        with self.assertRaises(build.Rejected) as raised:
            self.publish("valid/inventory-release-a.json")
        self.assertEqual(raised.exception.reasons, ["UNSAFE_LINK"])

    def test_recovery_copy_is_readable_from_disk_and_has_no_remote_assets(self):
        self.publish("valid/inventory-release-b.json")
        recovery = self.out / "current/recovery"
        index = recovery / "index.html"
        self.assertTrue(index.is_file())
        pages = list(recovery.rglob("*.html"))
        self.assertGreater(len(pages), 10)
        for page in pages:
            text = page.read_text()
            self.assertNotRegex(text, r'(?:src|<link[^>]+href)="(?:https?:)?//')
            self.assertNotIn("<script", text)
            for link in re.findall(r'href="([^"#]+)', text):
                if not re.match(r"[a-z]+:", link):
                    self.assertTrue((page.parent / link).resolve().is_file(), f"{page.name}: {link}")

    def test_required_destinations_exist(self):
        self.publish("valid/inventory-release-b.json")
        for name in ("getting-started", "configuration", "implementation", "recovery"):
            self.assertTrue((self.out / "current/docs" / name / "index.html").is_file(), name)


if __name__ == "__main__":
    unittest.main()
