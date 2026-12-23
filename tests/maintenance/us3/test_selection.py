"""US3: FR-005-06. UPD-02, MAINT-02. Signed, eligible, unchanged base."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/selection"))
import selection  # noqa: E402

FIX = ROOT / "tests/maintenance/fixtures"
load = lambda name: json.loads((FIX / name).read_text())
NOW = "2026-12-22T01:00:00Z"


def keypair(folder, name):
    key, public = folder / f"{name}.key", folder / f"{name}.pub"
    subprocess.run(["openssl", "genpkey", "-algorithm", "ed25519", "-out", str(key)], check=True, capture_output=True)
    subprocess.run(["openssl", "pkey", "-in", str(key), "-pubout", "-out", str(public)], check=True,
                   capture_output=True)
    return key, public.read_text()


def sign(folder, manifest, key):
    data, sig = folder / "m.json", folder / "m.sig"
    data.write_text(json.dumps(manifest))
    subprocess.run(["openssl", "pkeyutl", "-sign", "-inkey", str(key), "-rawin", "-in", str(data),
                    "-out", str(sig)], check=True, capture_output=True)
    return data.read_bytes(), sig.read_bytes()


class Selection(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.key, public = keypair(self.dir, "release")
        self.trust = {"release-signer": {"publicKey": public, "expiresAt": "2027-01-01T00:00:00Z",
                                         "revoked": False}}
        self.a, self.b = load("valid/release-a.json"), load("valid/release-b.json")

    def codes(self, candidate, active=None, signed=None, **changes):
        data, sig = signed or sign(self.dir, candidate, self.key)
        context = {"now": NOW, "platform": "linux/amd64", "active": active or self.a, "signer": "release-signer",
                   "trust": self.trust, "revokedReleases": [], "expectedActiveRevision": "revision-1",
                   "activeRevision": "revision-1", **changes}
        return selection.check(data, sig, context)

    def test_newer_signed_release_is_eligible(self):
        self.assertEqual(self.codes(self.b), [])

    def test_each_defect_is_refused(self):
        data, sig = sign(self.dir, self.b, self.key)
        other, _ = keypair(self.dir, "other")
        self.assertEqual(self.codes(self.b, signed=(data.replace(b"1.1.0", b"9.9.9"), sig)), ["BAD_SIGNATURE"])
        self.assertEqual(self.codes(self.b, signed=sign(self.dir, self.b, other)), ["BAD_SIGNATURE"])
        self.assertEqual(self.codes(self.b, signer="stranger"), ["UNTRUSTED_SIGNER"])
        self.assertEqual(self.codes(self.b, now="2027-02-01T00:00:00Z"), ["SIGNER_EXPIRED"])
        self.assertEqual(self.codes(self.b, trust={"release-signer": {**self.trust["release-signer"],
                                                                     "revoked": True}}), ["SIGNER_REVOKED"])
        self.assertEqual(self.codes({**self.b, "expiresAt": "2026-12-01T00:00:00Z"}), ["RELEASE_EXPIRED"])
        self.assertEqual(self.codes(self.b, revokedReleases=["release-b"]), ["RELEASE_REVOKED"])
        self.assertEqual(self.codes(load("invalid/wrong-platform.json")), ["WRONG_PLATFORM"])
        self.assertEqual(self.codes(self.b, **load("invalid/concurrent-edit.json")), ["STALE_REVISION"])
        self.assertEqual(self.codes({**self.b, "schemaVersion": "2.0.0"}), ["UNSUPPORTED_VERSION"])
        broken = json.loads(json.dumps(self.b))
        broken["components"][0]["image"] = "example.invalid/gateway:latest"
        self.assertEqual(self.codes(broken), ["SCHEMA"])

    def test_downgrade_only_to_a_declared_compatible_release(self):
        self.assertEqual(self.codes(self.a, active=self.b), [])
        fixture = load("invalid/prohibited-rollback.json")
        self.assertEqual(self.codes(fixture["candidate"], active=fixture["active"]), ["PROHIBITED_ROLLBACK"])

    def test_site_validation_is_reused(self):
        site = json.loads((ROOT / "tests/fixtures/site/v1/invalid/unverified-origin.json").read_text())
        self.assertEqual(self.codes(self.b, site=site), ["SITE_INVALID"])


if __name__ == "__main__":
    unittest.main()
