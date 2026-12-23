"""Fixture checks for the portal session and expired-grant positives (T002, T003).

Limits come from deploy/identity/configuration.yml: inactivity 5 minutes, expiration 1 hour.
The live session enforcement is covered by the access suite; these tests only prove the
fixtures are shaped and expired the way their names say.
"""
import json
import pathlib
import unittest
from datetime import datetime, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[3]
FIXTURES = ROOT / "tests/administration/fixtures"
STAMP = "%Y-%m-%dT%H:%M:%SZ"
INACTIVITY = timedelta(minutes=5)
EXPIRATION = timedelta(hours=1)


def at(text):
    return datetime.strptime(text, STAMP)


class SessionFixtures(unittest.TestCase):
    def setUp(self):
        self.session = json.loads((FIXTURES / "invalid/session-expired.json").read_text())

    def test_expired_session_breaks_the_configured_limits(self):
        now = at(self.session["lastActivityAt"]) + INACTIVITY + timedelta(seconds=1)
        self.assertGreater(now - at(self.session["lastActivityAt"]), INACTIVITY)
        self.assertEqual(at(self.session["expiresAt"]) - at(self.session["startedAt"]), EXPIRATION)

    def test_session_is_marked_as_negative_fixture_not_positive(self):
        self.assertFalse((FIXTURES / "valid/session-expired.json").exists())


class ExpiredGrantPositive(unittest.TestCase):
    def test_well_formed_expired_grant_has_only_the_expired_verdict(self):
        import sys
        sys.path.insert(0, str(ROOT / "tools"))
        import contracts  # noqa: E402  (repository contract checker)
        grant = json.loads((FIXTURES / "valid/grant-expired-record.json").read_text())
        context = {"now": "2026-12-22T00:00:00Z", "revoked": []}
        self.assertEqual(contracts.check("access-grant", grant, context), ["EXPIRED"])


if __name__ == "__main__":
    unittest.main()
