"""FR-005-06: the 15-minute policy availability check (tools/maintenance/policy/policy.py).

The entrypoint is read-only: it verifies a candidate manifest (signature,
trust, expiry, revocation, platform, digests) through the selection module
and never activates. Exit 0 = eligible, 1 = refused, 2 = unreadable input.
"""
import base64
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
POLICY = ROOT / "tools/maintenance/policy/policy.py"
FIX = ROOT / "tests/maintenance/fixtures"
load = lambda name: json.loads((FIX / name).read_text())  # noqa: E731
NOW = "2026-12-24T01:00:00Z"


def keypair(folder, name):
    key, public = folder / f"{name}.key", folder / f"{name}.pub"
    subprocess.run(["openssl", "genpkey", "-algorithm", "ed25519", "-out", str(key)], check=True, capture_output=True)
    subprocess.run(["openssl", "pkey", "-in", str(key), "-pubout", "-out", str(public)], check=True,
                   capture_output=True)
    return key, public.read_text()


def canonical(manifest):
    return json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()


def sign(folder, manifest, key):
    data, sig = folder / "m.json", folder / "m.sig"
    data.write_bytes(canonical(manifest))
    subprocess.run(["openssl", "pkeyutl", "-sign", "-inkey", str(key), "-rawin", "-in", str(data),
                    "-out", str(sig)], check=True, capture_output=True)
    return base64.b64encode(sig.read_bytes()).decode()


class PolicyCheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.key, public = keypair(self.dir, "release")
        self.trust = {"release-signer": {"publicKey": public, "expiresAt": "2027-01-01T00:00:00Z",
                                         "revoked": False}}
        self.active, self.candidate = load("valid/release-a.json"), load("valid/release-b.json")

    def run_check(self, policy, state=None):
        path = self.dir / "policy.json"
        path.write_text(json.dumps(policy))
        before = path.read_bytes()
        result = subprocess.run([sys.executable, "-I", str(POLICY), "check", str(path), str(state or self.dir)],
                                capture_output=True, text=True)
        self.assertEqual(before, path.read_bytes(), "check must not modify the policy file")
        return result

    def policy(self, **changes):
        return {"manifest": self.candidate, "signature": sign(self.dir, self.candidate, self.key),
                "signer": "release-signer", "platform": "linux/amd64", "active": self.active,
                "revokedReleases": [], "expectedActiveRevision": "revision-1",
                "activeRevision": "revision-1", "trust": self.trust, "now": NOW, **changes}

    def test_eligible_candidate_exits_zero_and_records_last_check(self):
        state = self.dir / "state"
        state.mkdir()
        result = self.run_check(self.policy(), state=state)
        self.assertEqual(result.returncode, 0, result.stderr)
        verdict = json.loads(result.stdout)
        self.assertEqual((verdict["eligible"], verdict["reasons"]), (True, []))
        self.assertEqual(json.loads((state / "last-check.json").read_text())["eligible"], True)

    def test_refusals_exit_one_with_reasons(self):
        other, _ = keypair(self.dir, "other")
        bad = self.policy(signature=sign(self.dir, self.candidate, other))
        result = self.run_check(bad)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(json.loads(result.stdout)["reasons"], ["BAD_SIGNATURE"])
        result = self.run_check(self.policy(signer="stranger"))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["reasons"], ["UNTRUSTED_SIGNER"])
        result = self.run_check(self.policy(manifest={**self.candidate, "expiresAt": "2026-12-01T00:00:00Z"},
                                            signature=sign(self.dir, {**self.candidate, "expiresAt": "2026-12-01T00:00:00Z"}, self.key)))
        self.assertEqual(result.returncode, 1)
        self.assertIn("RELEASE_EXPIRED", json.loads(result.stdout)["reasons"])

    def test_malformed_and_missing_input_exit_two(self):
        path = self.dir / "broken.json"
        path.write_text("{not json")
        result = subprocess.run([sys.executable, "-I", str(POLICY), "check", str(path), str(self.dir)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        result = subprocess.run([sys.executable, "-I", str(POLICY), "check",
                                 str(self.dir / "absent.json"), str(self.dir)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)

    def test_wrong_verb_and_arity_are_usage_errors(self):
        self.assertNotEqual(subprocess.run([sys.executable, "-I", str(POLICY), "activate"],
                                           capture_output=True).returncode, 0)
        self.assertNotEqual(subprocess.run([sys.executable, "-I", str(POLICY), "check"],
                                           capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
