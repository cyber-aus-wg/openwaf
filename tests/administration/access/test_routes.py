"""Live routes through the shipped proxy and identity images.

FR-003-01, FR-003-02; PORT-03 (loopback profile), IDENTITY-01 (refusals).
Approved sign-in needs a WebAuthn authenticator and is in the browser tests.
Needs Docker, the .NET SDK, Hugo, curl and OpenSSL; a missing tool is an error.
"""
import json
import socket
import unittest

from rig import HOST, Stack

PROTECTED = ("/", "/docs/", "/docs/recovery/", "/data/portal.json", "/recovery/index.html",
             "/_framework/blazor.webassembly.js", "/logo.png", "/routes.json", "/no/such/page")


class Routes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stack = Stack().__enter__()
        cls.addClassCleanup(cls.stack.__exit__, None, None, None)

    def refused(self, path, *arguments):
        _, status, body = self.stack.curl(path, *arguments)
        self.assertEqual(status, 302, f"{path}: {body[:300]}")
        self.assertIn(f"location: {self.stack.url}/auth/?rd=", body.lower().replace("%3a", ":"))
        self.assertNotIn('"componentId"', body)

    def test_every_route_refuses_an_anonymous_request(self):
        for path in PROTECTED:
            with self.subTest(path):
                self.refused(path)

    def test_forged_identity_headers_grant_nothing(self):
        self.refused("/data/portal.json", "-H", "Remote-User: admin-a", "-H", "Remote-Groups: openwaf-admins",
                     "-H", "X-Original-URL: https://elsewhere.openwaf.test/")

    def test_password_alone_is_refused(self):
        for actor in ("admin-a", "user-a"):
            with self.subTest(actor):
                jar = self.stack.folder / f"{actor}.cookies"
                _, status, body = self.stack.curl(
                    "/auth/api/firstfactor", "-c", str(jar), "-H", "Content-Type: application/json", "--data",
                    json.dumps({"username": actor, "password": self.stack.password, "keepMeLoggedIn": False}))
                self.assertEqual(status, 200, body)
                _, status, body = self.stack.curl("/data/portal.json", "-b", str(jar))
                self.assertIn(status, (302, 403), body[:300])
                self.assertNotIn('"componentId"', body)

    def test_another_name_gets_no_certificate_or_page(self):
        code, status, _ = self.stack.curl("/", "-k", host="public.openwaf.test")
        self.assertNotEqual(code, 0)
        self.assertEqual(status, 0)

    def test_only_the_stated_address_listens(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(("192.0.2.1", 9))  # no packet is sent
            other = probe.getsockname()[0]
        self.assertFalse(other.startswith("127."), "no second address to test from")
        for address in (other, "[::1]"):
            with self.subTest(address):
                code, status, _ = self.stack.curl("/", address=address.strip("[]"))
                self.assertEqual((status, code != 0), (0, True))

    def test_identity_is_not_published(self):
        self.assertEqual(self.stack.compose("ps", "--format", "{{.Publishers}}", "identity").count("127.0.0.1"), 0)

    def test_z_loss_of_identity_closes_protected_pages(self):
        self.stack.compose("stop", "identity")
        try:
            for path in ("/", "/data/portal.json", "/docs/recovery/"):
                _, status, body = self.stack.curl(path)
                self.assertGreaterEqual(status, 500, path)
                self.assertNotIn('"componentId"', body)
        finally:
            self.stack.compose("start", "identity")


if __name__ == "__main__":
    unittest.main()
