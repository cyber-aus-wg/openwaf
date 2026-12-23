"""H-05: the SBOM licence check fails closed. One bad fixture per failure, and a good fixture that passes.

Synthetic SPDX documents only. The real check runs on the SBOM of each image digest (see docs/maintenance).
"""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/release"))
import licence_gate  # noqa: E402

ALLOW = ["MIT", "BSD-3-Clause", "Apache-2.0", "GPL-2.0-only"]
NOTICES = "# Notices\n\n## Included\n\nlibfoo 1.0 is MIT and bar 2.0 is BSD-3-Clause.\n"


def package(name, version="1.0", concluded="MIT", declared="NOASSERTION"):
    return {"name": name, "versionInfo": version, "licenseConcluded": concluded, "licenseDeclared": declared}


def sbom(*packages):
    return {"spdxVersion": "SPDX-2.3", "packages": list(packages)}


def add(doc, pkg):
    """Add a package and a notices line for it, so only the licence under test can fail."""
    doc["sboms"][0]["spdx"]["packages"].append(pkg)
    doc["notices"] += f"\n{pkg['name']} {pkg['versionInfo']} is {pkg.get('licenseConcluded', 'NOASSERTION')}.\n"


def positive():
    return {
        "allow": ALLOW,
        "notices": NOTICES,
        "sources": {},
        "sboms": [{"ref": "openwaf/app@sha256:" + "1" * 64,
                   "spdx": sbom(package("libfoo", concluded="MIT"), package("bar", "2.0", "BSD-3-Clause"))}],
    }


class Licence(unittest.TestCase):
    def check(self, change, code=None, promote=False):
        doc = positive()
        change(doc)
        result = licence_gate.evaluate(doc)
        self.assertEqual(result["promote"], promote, result)
        if code:
            self.assertIn(code, [r.split(":")[0] for r in result["reasons"]], result)
        return result

    def test_good_fixture_passes(self):
        self.check(lambda d: None, promote=True)

    def test_a_missing_sbom_is_an_error_not_a_pass(self):
        self.check(lambda d: d["sboms"][0].update(spdx=None), "SBOM_MISSING")

    def test_no_sboms_at_all_is_an_error(self):
        self.check(lambda d: d.update(sboms=[]), "NO_SBOM")

    def test_no_licence_or_not_asserted_fails(self):
        self.check(lambda d: add(d, package("nolic", concluded="NOASSERTION")),
                   "LICENCE_MISSING")
        self.check(lambda d: add(d, 
            {"name": "bare", "versionInfo": "1"}), "LICENCE_MISSING")

    def test_declared_licence_is_used_when_concluded_is_not_asserted(self):
        self.check(lambda d: add(d, 
            package("decl", concluded="NOASSERTION", declared="MIT")), promote=True)

    def test_unrecognised_licence_reference_fails(self):
        self.check(lambda d: add(d, 
            package("odd", concluded="LicenseRef-abc123")), "LICENCE_UNRECOGNISED")

    def test_licence_outside_the_allow_list_fails(self):
        self.check(lambda d: add(d, 
            package("proprietary", concluded="LicenseRef-Commercial")), "LICENCE_UNRECOGNISED")
        self.check(lambda d: add(d, 
            package("other", concluded="EPL-2.0")), "LICENCE_NOT_ALLOWED")

    def test_every_alternative_in_an_expression_must_be_allowed(self):
        self.check(lambda d: add(d, 
            package("mixed", concluded="MIT AND EPL-2.0")), "LICENCE_NOT_ALLOWED")
        self.check(lambda d: add(d, 
            package("choice", concluded="(MIT OR EPL-2.0)")), promote=True)
        self.check(lambda d: add(d, 
            package("exc", concluded="GPL-2.0-only WITH Classpath-exception-2.0")), "LICENCE_NOT_ALLOWED")

    def test_package_without_a_notices_entry_fails(self):
        self.check(lambda d: d["sboms"][0]["spdx"]["packages"].append(package("unlisted", concluded="MIT")),
                   "NOTICE_MISSING")

    def test_notice_match_is_by_whole_word(self):
        self.check(lambda d: d["sboms"][0]["spdx"]["packages"].append(package("lib", concluded="MIT")),
                   "NOTICE_MISSING")

    def test_agpl_without_a_source_reference_for_that_version_fails(self):
        def agpl(d):
            d["allow"].append("AGPL-3.0-only")
            d["notices"] += "\nagpl-app 9.0 is AGPL-3.0-only.\n"
            add(d, package("agpl-app", "9.0", "AGPL-3.0-only"))
        self.check(agpl, "AGPL_SOURCE_MISSING")

    def test_agpl_with_a_source_reference_for_the_exact_version_passes(self):
        def agpl(d):
            d["allow"].append("AGPL-3.0-only")
            d["notices"] += "\nagpl-app 9.0 is AGPL-3.0-only.\n"
            add(d, package("agpl-app", "9.0", "AGPL-3.0-only"))
            d["sources"] = {"agpl-app@9.0": {"sourceRef": "https://example.org/src/agpl-app/9.0"}}
        self.check(agpl, promote=True)

    def test_agpl_source_for_another_version_does_not_count(self):
        def agpl(d):
            d["allow"].append("AGPL-3.0-only")
            d["notices"] += "\nagpl-app 9.0 is AGPL-3.0-only.\n"
            add(d, package("agpl-app", "9.0", "AGPL-3.0-only"))
            d["sources"] = {"agpl-app@8.9": {"sourceRef": "https://example.org/src/agpl-app/8.9"}}
        self.check(agpl, "AGPL_SOURCE_MISSING")

    def test_each_image_is_checked_separately(self):
        def second(d):
            d["sboms"].append({"ref": "openwaf/other@sha256:" + "2" * 64, "spdx": sbom(package("x", concluded="EPL-2.0"))})
        result = self.check(second, "LICENCE_NOT_ALLOWED")
        self.assertTrue(any("openwaf/other" in r or "x@" in r for r in result["reasons"]), result)

    def test_command_line_exit_codes(self):
        script = str(ROOT / "tools/release/licence_gate.py")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.json"
            run = lambda: subprocess.run([sys.executable, "-I", script, str(path)],
                                         capture_output=True, text=True).returncode
            path.write_text(json.dumps(positive()))
            self.assertEqual(run(), 0)
            blocked = positive()
            blocked["sboms"][0]["spdx"] = None
            path.write_text(json.dumps(blocked))
            self.assertEqual(run(), 1)
            path.write_text("[")
            self.assertEqual(run(), 2)


class Shipped(unittest.TestCase):
    def test_the_allow_list_and_sources_files_are_well_formed(self):
        allow = json.loads((ROOT / "tools/release/licence-allow.json").read_text())
        self.assertTrue(allow["allow"])
        self.assertEqual(allow["status"], "proposed: owner approval required")
        self.assertIsInstance(json.loads((ROOT / "tools/release/licence-sources.json").read_text()), dict)


if __name__ == "__main__":
    unittest.main()
