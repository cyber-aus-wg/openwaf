"""VUL-10: advisory sources are recorded, not implied (FR-005-01, T022/T023).

The approved upstream, the feed owner and the signed offline mirror path are
named in ops/advisories/, and shared fixtures live under
tests/fixtures/advisories/ so every consumer uses the same examples.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/assessment"))
import assessment as a  # noqa: E402

FIXTURES = ROOT / "tests/fixtures/advisories"
NOW = "2026-12-25T06:00:00Z"


def load(name):
    return json.loads((FIXTURES / name).read_text())


class AdvisoryFixtures(unittest.TestCase):
    def test_valid_feed_fixture_records_provenance(self):
        feed = load("valid/feed.json")
        state = a.refresh(feed, NOW, data=json.dumps(feed).encode(),
                          published=feed["publishedAt"], expires=feed["expiresAt"])
        self.assertEqual(state["source"], feed["source"])
        self.assertEqual(state["lastSuccessAt"], NOW)
        self.assertEqual(state["scannerVersion"], feed["scannerVersion"])
        self.assertRegex(state["feedSha256"], "^sha256:[0-9a-f]{64}$")
        self.assertEqual(a.feed_gaps(state, NOW), [])

    def test_stale_feed_fixture_is_flagged_incomplete(self):
        feed = load("invalid/stale-feed.json")
        self.assertIn("FEED_STALE", a.feed_gaps(feed, NOW))
        self.assertIn("FEED_EXPIRED", a.feed_gaps(feed, NOW))

    def test_ops_record_names_the_owner_and_the_approved_upstream(self):
        readme = (ROOT / "ops/advisories/README.md").read_text()
        self.assertIn("Maryanne Lynch", readme)
        self.assertIn("advisories.openwaf.test", readme)
        self.assertIn("/var/lib/openwaf/maintenance/mirror", readme)
        self.assertNotIn("There is no default upstream or key", readme)


if __name__ == "__main__":
    unittest.main()
