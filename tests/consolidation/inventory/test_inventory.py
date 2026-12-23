"""009 T005 / T006 · FR-009-01 · CON-01: the inventory detects omissions and mismatches.

Standard library only. Fixtures are synthetic and live beside this file. The
tests use the tool at tools/consolidation/inventory.py and assert on the entry
that changed, so a failure names the inventory entry rather than only a count.

Run: python3 -m unittest -v tests/consolidation/inventory/test_inventory.py
"""
import copy
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FIXTURES = Path(__file__).resolve().parent / "fixtures"
TOOL = ROOT / "tools/consolidation/inventory.py"


def load_tool():
    spec = importlib.util.spec_from_file_location("openwaf_consolidation_inventory", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


inv = load_tool()


def sha256_of(path):
    return "sha256:" + hashlib.sha256(Path(path).read_bytes()).hexdigest()


def valid_document():
    return json.loads((FIXTURES / "valid-inventory.json").read_text(encoding="utf-8"))


def entry(document, entry_id):
    matches = [item for item in document["entries"] if item["id"] == entry_id]
    if len(matches) != 1:
        raise AssertionError(f"fixture has no single entry {entry_id!r}")
    return matches[0]


def observed_for(document):
    """What an honest observer reports for the approved document, without changes."""
    gateway = entry(document, "gateway-image")
    helper = entry(document, "gateway-helper")
    return {
        "gateway-image": {
            "digest": gateway["digest"],
            "platform": gateway["platform"],
            "layers": [entry(document, layer)["digest"] for layer in gateway["layers"]],
        },
        "gateway-helper": {"digest": helper["digest"]},
    }


def problems_for(problems, entry_id):
    return [item for item in problems if item.get("entry") == entry_id]


class ValidationTests(unittest.TestCase):
    def test_valid_fixture_has_no_problems(self):
        self.assertEqual(inv.validate_inventory(valid_document()), [])

    def test_unknown_values_fail_and_name_the_entry(self):
        for bad in ["unknown", "Unknown", "unrecorded", "", "TBD", "latest", "n/a", None]:
            for field in ["licence", "version", "origin", "owner", "purpose"]:
                with self.subTest(field=field, value=bad):
                    document = valid_document()
                    entry(document, "policy-layer")[field] = bad
                    problems = inv.validate_inventory(document)
                    self.assertTrue(
                        problems_for(problems, "policy-layer"),
                        f"{field}={bad!r} must fail and name policy-layer, got {problems!r}",
                    )

    def test_missing_required_field_fails_and_names_the_entry(self):
        for field in ["origin", "licence", "version", "support", "platform",
                      "digest", "purpose", "owner"]:
            with self.subTest(field=field):
                document = valid_document()
                del entry(document, "base-layer")[field]
                problems = inv.validate_inventory(document)
                self.assertTrue(
                    problems_for(problems, "base-layer"),
                    f"missing {field} must fail and name base-layer, got {problems!r}",
                )

    def test_unknown_support_status_or_date_fails(self):
        for support in [{"status": "unknown"}, {"status": "supported"},
                        {"status": "supported", "until": "soon"}, "2099-12-31"]:
            with self.subTest(support=support):
                document = valid_document()
                entry(document, "base-layer")["support"] = support
                problems = inv.validate_inventory(document)
                self.assertTrue(problems_for(problems, "base-layer"), problems)

    def test_digest_must_be_full_sha256(self):
        for digest in ["sha256:abc", "md5:" + "a" * 32, "latest", "sha256:" + "A" * 64]:
            with self.subTest(digest=digest):
                document = valid_document()
                entry(document, "gateway-helper")["digest"] = digest
                problems = inv.validate_inventory(document)
                self.assertTrue(problems_for(problems, "gateway-helper"), problems)

    def test_image_must_list_only_known_layers(self):
        document = valid_document()
        entry(document, "gateway-image")["layers"] = ["base-layer", "not-an-entry"]
        problems = inv.validate_inventory(document)
        self.assertTrue(problems_for(problems, "gateway-image"), problems)

    def test_unknown_extra_key_fails_rather_than_being_ignored(self):
        document = valid_document()
        entry(document, "base-layer")["sourceGuess"] = "debian"
        problems = inv.validate_inventory(document)
        self.assertTrue(problems_for(problems, "base-layer"), problems)


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.document = valid_document()

    def test_honest_observation_has_no_differences(self):
        self.assertEqual(inv.compare_inventories(self.document, observed_for(self.document)), [])

    def test_omitted_third_party_layer_is_named(self):
        observed = observed_for(self.document)
        observed["gateway-image"]["layers"] = [entry(self.document, "policy-layer")["digest"]]
        problems = inv.compare_inventories(self.document, observed)
        named = problems_for(problems, "base-layer")
        self.assertTrue(named, f"omitted base-layer must be named, got {problems!r}")
        self.assertEqual(named[0].get("problem"), "omitted")

    def test_unapproved_layer_is_reported(self):
        observed = observed_for(self.document)
        observed["gateway-image"]["layers"].append("sha256:" + "0" * 64)
        problems = inv.compare_inventories(self.document, observed)
        self.assertTrue(problems_for(problems, "gateway-image"), problems)

    def test_layer_order_change_is_reported(self):
        observed = observed_for(self.document)
        observed["gateway-image"]["layers"].reverse()
        problems = inv.compare_inventories(self.document, observed)
        self.assertTrue(problems_for(problems, "gateway-image"), problems)

    def test_replaced_mounted_binary_is_named(self):
        helper = FIXTURES / "gateway-helper-replaced.sh"
        observed = observed_for(self.document)
        observed["gateway-helper"] = {"digest": sha256_of(helper)}
        problems = inv.compare_inventories(self.document, observed)
        named = problems_for(problems, "gateway-helper")
        self.assertTrue(named, f"replaced gateway-helper must be named, got {problems!r}")
        self.assertEqual(named[0].get("problem"), "digest-mismatch")

    def test_missing_observation_is_not_a_clean_result(self):
        observed = observed_for(self.document)
        del observed["gateway-helper"]
        problems = inv.compare_inventories(self.document, observed)
        self.assertTrue(problems_for(problems, "gateway-helper"), problems)

    def test_image_digest_change_is_named(self):
        observed = observed_for(self.document)
        observed["gateway-image"]["digest"] = "sha256:" + "f" * 64
        problems = inv.compare_inventories(self.document, observed)
        named = problems_for(problems, "gateway-image")
        self.assertTrue(named, problems)
        self.assertEqual(named[0].get("problem"), "digest-mismatch")

    def test_unapproved_observed_entry_is_named(self):
        observed = observed_for(self.document)
        observed["extra-tool"] = {"digest": "sha256:" + "1" * 64}
        problems = inv.compare_inventories(self.document, observed)
        self.assertTrue(problems_for(problems, "extra-tool"), problems)

    def test_observe_file_hashes_the_exact_bytes(self):
        path = FIXTURES / "gateway-helper-replaced.sh"
        self.assertEqual(inv.observe_file(path), {"digest": sha256_of(path)})

    def test_observe_file_refuses_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            inv.observe_file(FIXTURES / "no-such-file")


class CommandLineTests(unittest.TestCase):
    def run_tool(self, *args):
        return subprocess.run([sys.executable, str(TOOL), *args],
                              capture_output=True, text=True, timeout=120)

    def test_validate_command_exits_zero_for_valid_fixture(self):
        result = self.run_tool("validate", str(FIXTURES / "valid-inventory.json"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_validate_command_refuses_unknown_value_and_names_entry(self):
        document = valid_document()
        entry(document, "base-layer")["licence"] = "unknown"
        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch) / "bad.json"
            path.write_text(json.dumps(document), encoding="utf-8")
            result = self.run_tool("validate", str(path))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("base-layer", result.stdout + result.stderr)

    def test_check_command_names_the_replaced_binary(self):
        helper = FIXTURES / "gateway-helper-replaced.sh"
        result = self.run_tool(
            "check", str(FIXTURES / "valid-inventory.json"),
            "--file", f"gateway-helper={helper}",
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("gateway-helper", result.stdout)


if __name__ == "__main__":
    unittest.main()
