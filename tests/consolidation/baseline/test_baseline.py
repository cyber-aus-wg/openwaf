"""Baseline citations and sanitisation for 009 (FR-009-01, FR-009-03, CON-01, CON-03).

Fails when a cited file:line no longer carries its token, when a declared service
no longer starts at its cited line, or when the sanitised image fixture holds
environment values, label values or personal contact details.
"""
import json
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.dont_write_bytecode = True


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def line_of(relative, number):
    lines = (ROOT / relative).read_text(encoding="utf-8").splitlines()
    return lines[number - 1] if 1 <= number <= len(lines) else ""


class CitationTests(unittest.TestCase):
    def test_every_build_and_mount_citation_holds_its_token(self):
        doc = load("build-and-mount-findings.json")
        entries = doc["buildInsideDocker"] + doc["sourceOrScriptMountedAtRunTime"]
        self.assertGreater(len(entries), 30)
        for entry in entries:
            with self.subTest(id=entry["id"]):
                text = line_of(entry["file"], entry["line"])
                self.assertIn(entry["token"], text,
                              f"{entry['id']}: {entry['file']}:{entry['line']} no longer holds the token")

    def test_every_service_starts_at_its_cited_line(self):
        doc = load("roles-and-delivery.json")
        for service in doc["services"]:
            with self.subTest(service=service["service"]):
                text = line_of(service["file"], service["lines"][0])
                self.assertRegex(text, rf"^\s{{2}}{re.escape(service['service'])}:\s*$")

    def test_delivery_citations_resolve(self):
        self.assertEqual(line_of("tools/build-images.sh", 23).strip(),
                         'docker build --quiet --tag "openwaf/$name:local" "$dir" >&2')
        self.assertIn('MONITORING_FILES = ("adapter", "exporter",', line_of("deploy/debian/install_appliance.py", 35))
        self.assertIn("RELEASE = ", line_of("deploy/debian/install_appliance.py", 26))


class SanitisationTests(unittest.TestCase):
    def test_image_fixture_holds_no_values_or_contacts(self):
        text = (HERE / "images.json").read_text(encoding="utf-8")
        self.assertNotRegex(text, r"[\w.+-]+@[\w-]+\.[a-z]{2,}", "email address in fixture")
        for image in load("images.json")["images"]:
            with self.subTest(raw=image["rawFile"]):
                self.assertTrue(all("=" not in name for name in image["envNames"]),
                                "an environment value reached the fixture")
                self.assertNotIn("labels", image)


if __name__ == "__main__":
    unittest.main()
