"""Gateway runtime qualification (FR-009-05, CON-05; T015 RED).

The policy below is a TEST-ONLY stub with synthetic values. It is not an approval:
the approved Alpine release, platform list and digest are not yet decided and
are recorded as candidates in the evidence notes. Every incompatible combination
must be rejected, and the observed version and module identity of the valid
running image must be recorded.
"""
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "tools" / "consolidation"))
import gateway  # noqa: E402

MODULE = "ngx_http_modsecurity_module.so"
DIGEST = "sha256:" + "a" * 64

TEST_POLICY = {
    "alpineReleases": ["9.99"],
    "platforms": ["linux/amd64"],
    "libc": "musl",
    "crsBranch": "4.25",
    "libmodsecurityMajor": "3",
    "requiredModules": [MODULE],
}


def stub_candidate(**overrides):
    observed = {
        "os": {"id": "alpine", "versionId": "9.99", "prettyName": "Alpine Linux (test stub)"},
        "platform": "linux/amd64",
        "nginx": "1.30.9",
        "crs": "4.25.2",
        "libc": "musl",
        "libmodsecurity": "3.0.18",
        "modules": {MODULE: DIGEST},
    }
    observed.update(overrides)
    return observed


def current_image_observation():
    text = (HERE / "probe-output-current.txt").read_text(encoding="utf-8")
    return gateway.parse_probe(text)


class ProbeParsingTests(unittest.TestCase):
    def test_probe_reports_debian_glibc_image_identity(self):
        observed = current_image_observation()
        self.assertEqual(observed["os"]["id"], "debian")
        self.assertEqual(observed["os"]["versionId"], "13")
        self.assertEqual(observed["platform"], "linux/amd64")
        self.assertEqual(observed["nginx"], "1.30.9")
        self.assertEqual(observed["crs"], "4.25.2")
        self.assertEqual(observed["libc"], "glibc")
        self.assertEqual(observed["libmodsecurity"], "3.0.18")
        self.assertEqual(observed["modules"][MODULE],
                         "sha256:004ace08efd77d73efab6b9d097550b8b8fab306e2daa94a588c3fc42c64a4d9")


class QualificationTests(unittest.TestCase):
    def test_approved_stub_candidate_passes(self):
        result = gateway.qualify(stub_candidate(), TEST_POLICY)
        self.assertEqual(result["verdict"], "Passed", result)
        self.assertEqual(result["findings"], [])

    def test_unsupported_alpine_release_is_rejected(self):
        result = gateway.qualify(stub_candidate(os={"id": "alpine", "versionId": "9.98"}), TEST_POLICY)
        self.assertEqual(result["verdict"], "Failed", result)
        self.assertTrue(any(f.startswith("os") and "9.98" in f for f in result["findings"]), result)

    def test_wrong_platform_is_rejected(self):
        result = gateway.qualify(stub_candidate(platform="linux/arm64"), TEST_POLICY)
        self.assertEqual(result["verdict"], "Failed", result)
        self.assertTrue(any(f.startswith("platform") for f in result["findings"]), result)

    def test_missing_module_is_rejected_by_name(self):
        result = gateway.qualify(stub_candidate(modules={}), TEST_POLICY)
        self.assertEqual(result["verdict"], "Failed", result)
        self.assertTrue(any(MODULE in f for f in result["findings"]), result)

    def test_incompatible_crs_release_is_rejected(self):
        for crs in ("4.24.0", "3.3.7", "4.2.1"):
            with self.subTest(crs=crs):
                result = gateway.qualify(stub_candidate(crs=crs), TEST_POLICY)
                self.assertEqual(result["verdict"], "Failed", result)
                self.assertTrue(any(f.startswith("crs") for f in result["findings"]), result)

    def test_current_debian_image_is_rejected(self):
        result = gateway.qualify(current_image_observation(), TEST_POLICY)
        self.assertEqual(result["verdict"], "Failed", result)
        self.assertTrue(any(f.startswith("os") for f in result["findings"]), result)
        self.assertTrue(any(f.startswith("libc") for f in result["findings"]), result)

    def test_record_holds_observed_version_and_module_identity(self):
        result = gateway.qualify(stub_candidate(), TEST_POLICY)
        record = result["record"]
        self.assertEqual(record["observed"]["crs"], "4.25.2")
        self.assertEqual(record["observed"]["nginx"], "1.30.9")
        self.assertEqual(record["moduleIdentity"][MODULE], DIGEST)

    def test_record_is_kept_for_the_rejected_running_image(self):
        result = gateway.qualify(current_image_observation(), TEST_POLICY)
        self.assertEqual(result["record"]["moduleIdentity"][MODULE],
                         "sha256:004ace08efd77d73efab6b9d097550b8b8fab306e2daa94a588c3fc42c64a4d9")


if __name__ == "__main__":
    unittest.main()
