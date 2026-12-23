"""T011: admission is tied to the policy the running gateway actually serves."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "deploy/appliance/activation"))

import readiness  # noqa: E402

RUNNING = {"revision": "site-r1", "release": "site-r1-abc", "mode": "enforce"}
ON_DISK = {"revision": "site-r1", "release": "site-r1-abc"}


class Readiness(unittest.TestCase):
    def test_matching_enforcing_gateway_is_ready(self):
        self.assertTrue(readiness.ready("site-r1", RUNNING, ON_DISK))

    def test_anything_else_is_not_ready(self):
        for running, on_disk in ((None, ON_DISK), (RUNNING, None),
                                 ({**RUNNING, "mode": "detection"}, ON_DISK),
                                 ({**RUNNING, "revision": "site-r0"}, ON_DISK),
                                 ({**RUNNING, "release": "old"}, ON_DISK),
                                 ({"revision": "site-r1"}, ON_DISK)):
            self.assertFalse(readiness.ready("site-r1", running, on_disk), (running, on_disk))


if __name__ == "__main__":
    unittest.main()
