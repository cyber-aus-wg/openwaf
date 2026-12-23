"""Consumer check for the setup-draft contract.

The producer (006) reads its own copy of the examples under tests/006-wizard/fixtures/draft/v1,
and its C# tests run that copy. This check keeps the feature copy byte-identical to the shared
examples, so the producer is tested against exactly what the contract says. The 007 importer
is the other listed consumer; it does not exist yet, so it has no test here (see the report).
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import contracts  # noqa: E402

SHARED = ROOT / "tests/fixtures/setup-draft/v1"
PRODUCER = ROOT / "tests/006-wizard/fixtures/draft/v1"


def files(folder):
    return sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file())


class ProducerCopy(unittest.TestCase):
    def test_producer_examples_match_the_shared_examples(self):
        self.assertEqual(files(PRODUCER), files(SHARED))
        for name in files(SHARED):
            self.assertEqual((PRODUCER / name).read_bytes(), (SHARED / name).read_bytes(), name)

    def test_producer_examples_get_the_shared_verdicts(self):
        import json
        spec = json.loads((PRODUCER / "expected.json").read_text())
        for case in spec["cases"]:
            text = (PRODUCER / case["file"]).read_text()
            with self.subTest(case=case["file"]):
                self.assertEqual(contracts.check_text("setup-draft", text, {}), case["expect"])


if __name__ == "__main__":
    unittest.main()
