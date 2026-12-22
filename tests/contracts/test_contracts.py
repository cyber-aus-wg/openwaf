"""Every shared example gets exactly the verdict written beside it."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import contracts  # noqa: E402


class SharedExamples(unittest.TestCase):
    def test_every_contract_has_examples(self):
        self.assertEqual(len(contracts.SCHEMAS), 12)
        for name in contracts.SCHEMAS:
            self.assertTrue((ROOT / "tests/fixtures" / name / "v1/expected.json").is_file(), name)

    def test_expected_verdicts(self):
        for expected in sorted((ROOT / "tests/fixtures").glob("*/v1/expected.json")):
            spec = json.loads(expected.read_text())
            listed = {case["file"] for case in spec["cases"]}
            present = {p.relative_to(expected.parent).as_posix() for p in expected.parent.glob("*valid/*.json")}
            self.assertEqual(present, listed, expected)
            for case in spec["cases"]:
                with self.subTest(contract=spec["contract"], case=case["file"]):
                    document = json.loads((expected.parent / case["file"]).read_text())
                    self.assertEqual(contracts.check(spec["contract"], document, case["context"]), case["expect"])

    def test_missing_contract_is_an_error_not_a_pass(self):
        with self.assertRaises(KeyError):
            contracts.check("no-such-contract", {}, {})

    def test_cli_exit_codes(self):
        base = ROOT / "tests/fixtures/site/v1"
        self.assertEqual(contracts.main(["site", str(base / "valid/candidate-b.json")]), 0)
        self.assertEqual(contracts.main(["site", str(base / "invalid/duplicate-hostname.json")]), 1)
        self.assertEqual(contracts.main(["site", str(base / "absent.json")]), 2)


if __name__ == "__main__":
    unittest.main()
