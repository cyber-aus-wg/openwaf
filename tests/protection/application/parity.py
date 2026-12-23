"""Application API and browser parity, direct origin against gateway (T008).

API-01, API-02, WEB-01, WEB-02. Synthetic origin and roles: not Goat, not IIS.
Loaded by tests/protection/us1/test_application.py.
"""
import base64
import gzip
import hashlib
import json
import sys
import unittest
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig"))
from rig import Rig  # noqa: E402

JSON = {"Content-Type": "application/json"}
ORIGIN = "origin-a.example.test"


class Parity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rig = Rig("app")
        cls.addClassCleanup(cls.rig.stop)
        result = cls.rig.activate([cls.rig.site("site-a"), cls.rig.site("site-b")], [cls.rig.policy()],
                                  "r1", expected="none")
        assert result["result"] == "accepted", result
        cls.rig.start()
        cls.direct = {"site": ORIGIN, "sni": ORIGIN, "port": cls.rig.port("origin-a")}

    def both(self, path, **request):
        """The same request on both paths, with the number of origin receipts."""
        found = []
        for route in (self.direct, {}):
            status, headers, body, case = self.rig.request(path, **request, **route)
            found.append((status, headers, body, self.rig.receipts(case)))
        return found

    def same(self, path, **request):
        direct, protected = self.both(path, **request)
        self.assertEqual(protected[0], direct[0], path)
        self.assertEqual(protected[1].get("Content-Type"), direct[1].get("Content-Type"), path)
        self.assertEqual(protected[2], direct[2], path)
        self.assertEqual((len(direct[3]), len(protected[3])), (1, 1), path)
        self.assertEqual(protected[3][0]["bytes"], direct[3][0]["bytes"], path)
        return protected

    def test_api_operations_are_equivalent(self):
        for path, request in (("/", {}), ("/compressed", {"headers": {"Accept-Encoding": "gzip"}}),
                              ("/download", {}), ("/me", {"headers": {"Cookie": "session=alice"}}),
                              ("/upload", {"method": "POST", "body": '{"name":"synthetic"}', "headers": JSON})):
            with self.subTest(path):
                self.same(path, **request)

    def test_roles_gain_nothing_through_the_gateway(self):
        for identity, status in ((None, 401), ("synthetic-admin", 200), ("synthetic-user", 403),
                                 ("synthetic-expired", 401), ("synthetic-revoked", 401), ("unknown", 401)):
            with self.subTest(identity):
                headers = {"Authorization": f"Bearer {identity}"} if identity else {}
                response = self.same("/admin", headers=headers)
                self.assertEqual(response[0], status)
                self.assertEqual(self.rig.rules(response[1]["X-Request-Id"]), [])

    def test_writes_happen_once_and_sessions_are_separate(self):
        sessions = {}
        for user in ("carol", "dave"):
            status, headers, _, case = self.rig.request("/app/session", method="POST",
                                                        body=json.dumps({"user": user}), headers=JSON)
            self.assertEqual((status, len(self.rig.receipts(case))), (200, 1))
            sessions[user] = {"Cookie": headers["Set-Cookie"].split(";")[0]}
        for user, cookie in sessions.items():
            status, _, _, case = self.rig.request("/app/notes", method="POST",
                                                  body=json.dumps({"text": f"note of {user}"}),
                                                  headers=JSON | cookie)
            self.assertEqual((status, len(self.rig.receipts(case))), (200, 1))
        for user, cookie in sessions.items():
            for route in (self.direct, {}):
                body = self.rig.request("/app/notes", headers=cookie, **route)[2]
                self.assertEqual(json.loads(body), {"user": user, "notes": [f"note of {user}"]})
        self.assertEqual(self.rig.request("/app/notes")[0], 401)

    def pin(self, crt):
        key = x509.load_pem_x509_certificate(Path(crt).read_bytes()).public_key()
        der = key.public_bytes(Encoding.DER, PublicFormat.SubjectPublicKeyInfo)
        return base64.b64encode(hashlib.sha256(der).digest()).decode()

    def browse(self, base, crt):
        done = self.rig.compose("--profile", "browser", "run", "--rm", "-T", "browser",
                                "python3", "-I", "/app/journey.py", base, self.pin(crt))
        return json.loads(done.stdout.strip().splitlines()[-1])

    def test_browser_journey_is_equivalent_and_isolated(self):
        seen = {}
        for name, base, crt in (
                ("direct", f"https://{ORIGIN}:8443", self.rig.dir / "origin-a.crt"),
                ("protected", "https://a.example.test:8443", self.rig.secrets / "tls/site-a.crt")):
            self.rig.compose("restart", "--timeout", "1", "origin-a")      # fresh application state
            self.rig.wait_ready()
            self.direct["port"] = self.rig.port("origin-a")
            seen[name] = self.browse(base, crt)
        protected = seen["protected"]
        self.assertEqual(protected["broken"] + protected["errors"], [])
        self.assertEqual(protected["users"]["alice"]["after"], ["O'Brien's goat"])
        self.assertEqual(protected["users"]["bob"], {**protected["users"]["bob"], "before": [], "after": ["Zoë 山羊"]})
        self.assertEqual(protected["users"]["alice"]["styled"], "rgb(0, 100, 0)")
        self.assertEqual(protected["first_after_logout"], 401)
        self.assertEqual((protected["first_cookie_count"], protected["second_cookie_count"]), (0, 1))
        unexpected = [r for r in protected["responses"] if r[3] >= 400 and r[2] != "/app/notes"]
        self.assertEqual(unexpected, [])
        for record in seen.values():          # assets load concurrently; order is not behaviour
            record["responses"].sort()
        for key in ("users", "responses", "navigations", "first_after_logout"):
            self.assertEqual(protected[key], seen["direct"][key], key)
