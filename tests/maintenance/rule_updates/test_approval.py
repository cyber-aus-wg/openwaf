"""T018 (RULE-07, FR-008-07): only the exact candidate a 005 signed manifest approves may proceed.

The approval is a 005 release manifest (schema 1.0.0), signed by a disposable Ed25519 key standing for
the independent release authority. It is built here by hand from the valid 005 fixture: the rule
archive and the complete candidate are components, the base revision is configurationRevision. The
canonical candidate digest is recomputed here with json and hashlib, not by the code under test.
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/rule_updates"))
sys.path.insert(0, str(ROOT / "tests/maintenance/rule_updates"))
import approval  # noqa: E402
import fixturegen  # noqa: E402

BASE = json.loads((ROOT / "tests/fixtures/release-manifest/v1/valid/release-b.json").read_text())
NOW = "2026-12-24T00:00:00Z"


def sha(char):
    return "sha256:" + char * 64


def candidate(**changes):
    value = {"provider": "owasp-crs", "version": "4.25.2", "archiveDigest": sha("a"), "signer": "F" * 40,
             "engine": "3.0.18", "approvedLine": "4.25", "platform": "linux/amd64", "baseRevision": "rev-1",
             "policyDigest": sha("b"), "localDigests": {"site-a": sha("c"), "site-b": sha("d")},
             "evidenceDigest": sha("e")}
    return {**value, **changes}


def candidate_digest(value):
    text = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(text.encode()).hexdigest()


def manifest(bound, *, release="crs-4.25.2", sequence=5, **changes):
    value = json.loads(json.dumps(BASE))
    value.update(release=release, sequence=sequence, expiresAt="2027-01-31T00:00:00Z",
                 configurationRevision=bound["baseRevision"], policyDigest=bound["policyDigest"],
                 components=[
                     {"id": "crs", "version": bound["version"], "digest": bound["archiveDigest"]},
                     {"id": "crs-candidate", "version": bound["version"], "digest": candidate_digest(bound)}],
                 evidence=[{"name": "replica", "digest": bound["evidenceDigest"]}],
                 restoreCompatibleWith=["crs-4.25.1"])
    value.update(changes)
    return value


class Approval(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = Path(tempfile.mkdtemp(prefix="openwaf-008-approval-"))
        cls.key, cls.public = fixturegen.keypair(cls.work, "release-authority")
        cls.other, _ = fixturegen.keypair(cls.work, "somebody-else")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work, ignore_errors=True)

    def setUp(self):
        self.state = Path(tempfile.mkdtemp(prefix="openwaf-008-approval-state-"))
        self.addCleanup(shutil.rmtree, self.state, ignore_errors=True)
        self.context = {
            "trust": {"authority": {"publicKey": self.public, "revoked": False,
                                    "expiresAt": "2028-01-01T00:00:00Z"}},
            "signer": "authority", "now": NOW, "platform": "linux/amd64",
            "active": {"release": "crs-4.25.1", "sequence": 4, "restoreCompatibleWith": []},
            "activeRevision": "rev-1", "revokedReleases": []}

    def ask(self, offered, document=None, key=None):
        data = signature = None
        if document is not None:
            data = json.dumps(document).encode()
            signature = fixturegen.sign(self.work, data, key or self.key)
        return approval.evaluate(self.state, offered, data, signature, self.context)

    def assert_held(self, result, reason):
        self.assertFalse(result["proceed"], result)
        self.assertEqual(result["state"], "PendingApproval")
        self.assertIn(reason, result["reasons"])
        self.assertFalse((self.state / "approvals.json").exists())

    def test_positive_control_the_exact_approved_candidate_proceeds(self):
        result = self.ask(candidate(), manifest(candidate()))
        self.assertEqual((result["proceed"], result["state"], result["reasons"]), (True, "Approved", []))

    def test_authentic_bytes_without_approval_are_held(self):
        self.assert_held(self.ask(candidate()), "APPROVAL_ABSENT")

    def test_altered_digest_under_the_same_tag_is_held(self):
        self.assert_held(self.ask(candidate(archiveDigest=sha("9")), manifest(candidate())),
                         "DIGEST_MISMATCH")

    def test_any_other_change_to_the_candidate_is_held(self):
        for change in ({"localDigests": {"site-a": sha("9")}}, {"engine": "3.0.19"}, {"signer": "A" * 40}):
            with self.subTest(change):
                self.assert_held(self.ask(candidate(**change), manifest(candidate())), "CANDIDATE_MISMATCH")

    def test_expired_manifest_is_held(self):
        self.assert_held(self.ask(candidate(), manifest(candidate(), expiresAt=NOW)), "RELEASE_EXPIRED")

    def test_wrong_platform_is_held(self):
        self.assert_held(self.ask(candidate(), manifest(candidate(), platform="linux/arm64")),
                         "WRONG_PLATFORM")
        self.assert_held(self.ask(candidate(platform="linux/arm64"), manifest(candidate())),
                         "WRONG_PLATFORM")

    def test_lower_unapproved_version_is_held(self):
        self.assert_held(self.ask(candidate(version="4.25.0", archiveDigest=sha("0")), manifest(candidate())),
                         "VERSION_NOT_APPROVED")

    def test_changed_base_revision_is_held(self):
        self.context["activeRevision"] = "rev-2"
        self.assert_held(self.ask(candidate(), manifest(candidate())), "STALE_REVISION")

    def test_wrong_signer_and_revoked_release_are_held(self):
        self.assert_held(self.ask(candidate(), manifest(candidate()), key=self.other), "BAD_SIGNATURE")
        self.context["revokedReleases"] = ["crs-4.25.2"]
        self.assert_held(self.ask(candidate(), manifest(candidate())), "RELEASE_REVOKED")

    def test_an_older_manifest_cannot_be_replayed(self):
        older = manifest(candidate(), sequence=5)
        newer_candidate = candidate(version="4.25.3", archiveDigest=sha("3"))
        self.assertTrue(self.ask(candidate(), older)["proceed"])
        self.assertTrue(self.ask(candidate(), older)["proceed"])   # the same approval, asked again
        newer = manifest(newer_candidate, release="crs-4.25.3", sequence=6)
        self.assertTrue(self.ask(newer_candidate, newer)["proceed"])
        replayed = self.ask(candidate(), older)
        self.assertEqual((replayed["proceed"], replayed["reasons"]), (False, ["REPLAYED_APPROVAL"]))
        other = manifest(candidate(), release="crs-4.25.2", sequence=6)
        self.assertEqual(self.ask(candidate(), other)["reasons"], ["REPLAYED_APPROVAL"])

    def test_only_public_key_verification_is_ever_run(self):
        document = manifest(candidate())
        data = json.dumps(document).encode()
        signature = fixturegen.sign(self.work, data, self.key)
        commands, real = [], subprocess.run

        def spy(command, *args, **kwargs):
            commands.append(command)
            return real(command, *args, **kwargs)

        with mock.patch("subprocess.run", spy):
            self.assertTrue(approval.evaluate(self.state, candidate(), data, signature, self.context)["proceed"])
        self.assertTrue(commands)
        for command in commands:
            self.assertIn("-verify", command)
            self.assertIn("-pubin", command)
            self.assertNotIn("-sign", command)


if __name__ == "__main__":
    unittest.main()
