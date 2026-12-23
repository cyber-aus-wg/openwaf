"""US1: publish a site without changing its behaviour.

FR-002-01..04; NET-03, NET-04, WEB-02, WEB-03, TLS-01, API-01..04, API-03, RES-02.
Synthetic origins stand in for Goat and IIS, so nothing here is a result for
the reference application. WEB-01 (browser) is not exercised.
"""
import gzip
import hashlib
import json
import socket
import ssl
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig"))
from rig import Rig  # noqa: E402

JSON = {"Content-Type": "application/json"}


class Sites(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rig = Rig("us1")
        cls.addClassCleanup(cls.rig.stop)
        cls.bundle = cls.rig.policy()
        result = cls.rig.activate(cls.sites(), [cls.bundle], "r1", expected="none")
        assert result["result"] == "accepted", result
        cls.rig.start()

    @classmethod
    def sites(cls, **changes):
        return [cls.rig.site("site-a", **changes), cls.rig.site("site-b")]

    def body(self, response):
        return json.loads(response[2])

    def test_each_hostname_reaches_only_its_own_origin(self):
        for site, origin in (("site-a", "origin-a"), ("site-b", "origin-b")):
            status, _, _, case = self.rig.request("/", site)
            self.assertEqual(status, 200)
            self.assertEqual(len(self.rig.receipts(case, origin)), 1)
            other = "origin-b" if origin == "origin-a" else "origin-a"
            self.assertEqual(self.rig.receipts(case, other), [])

    def test_unknown_hosts_never_reach_an_origin(self):
        with self.assertRaises(OSError):
            self.rig.request("/", "unknown.example.test")
        for host in ("unknown.example.test", "b.example.test"):
            status, _, _, case = self.rig.request("/", host, sni="a.example.test")
            self.assertEqual(status, 421, host)
            self.assertEqual(self.rig.receipts(case) + self.rig.receipts(case, "origin-b"), [])

    def test_forwarding_headers_from_an_untrusted_client_are_rebuilt(self):
        status, _, _, case = self.rig.request("/", headers={
            "X-Forwarded-For": "203.0.113.9", "X-Real-IP": "203.0.113.9", "Forwarded": "for=203.0.113.9",
            "X-Forwarded-Host": "evil.example.test", "X-Forwarded-Proto": "http", "X-Request-Id": "forged"})
        received = self.rig.receipts(case)[0]["headers"]
        self.assertEqual(status, 200)
        self.assertNotIn("203.0.113.9", json.dumps(received))
        self.assertNotIn("Forwarded", received)
        self.assertEqual((received["X-Forwarded-Host"], received["X-Forwarded-Proto"], received["Host"]),
                         ("a.example.test", "https", "a.example.test"))
        self.assertRegex(received["X-Request-Id"], "^[0-9a-f]{32}$")

    def test_api_behaviour_is_preserved(self):
        anonymous, user, admin = (self.rig.request("/admin", headers=h)[0] for h in (
            {}, {"Authorization": "Bearer synthetic-user"}, {"Authorization": "Bearer synthetic-admin"}))
        self.assertEqual((anonymous, user, admin), (401, 403, 200))

    def test_sessions_cookies_cache_redirect_and_compression(self):
        _, headers, _, _ = self.rig.request("/login", method="POST", body='{"user":"alice"}', headers=JSON)
        self.assertEqual(headers["Set-Cookie"], "session=alice; Path=/; Secure; HttpOnly")
        for user in ("alice", "bob"):
            response = self.rig.request("/me", headers={"Cookie": f"session={user}"})
            self.assertEqual(self.body(response)["cookie"], f"session={user}")
            self.assertEqual(response[1]["Cache-Control"], "private, no-store")
        self.assertIsNone(self.body(self.rig.request("/me"))["cookie"])
        status, headers, body, _ = self.rig.request("/redirect")
        self.assertEqual((status, headers["Location"]), (302, "https://a.example.test/goat"))
        _, headers, body, _ = self.rig.request("/compressed", headers={"Accept-Encoding": "gzip"})
        self.assertEqual((headers["Content-Encoding"], headers["Content-Type"]), ("gzip", "text/plain"))
        self.assertEqual(gzip.decompress(body), b"synthetic " * 200)

    def test_responses_disclose_no_private_origin(self):
        for path in ("/", "/redirect", "/me"):
            _, headers, body, _ = self.rig.request(path)
            seen = json.dumps(headers) + body.decode(errors="replace")
            for secret in ("origin-a.example.test", "8443", "SyntheticOrigin", "nginx/"):
                self.assertNotIn(secret, seen.replace(headers["X-Request-Id"], ""), path)

    def test_legitimate_inputs_complete(self):
        corpus = ["O'Brien & Sons, \"quoted\"; semi-colon.", "Zoë 山羊 🐐 naïve façade",
                  "A long description of a goat. " * 200, "price < 10 and size > 3", "please select one from the list"]
        for text in corpus:
            with self.subTest(text=text[:30]):
                body = json.dumps({"description": text}).encode()
                status, _, _, case = self.rig.request("/items", method="POST", body=body, headers=JSON)
                self.assertEqual(status, 200)
                self.assertEqual(self.rig.receipts(case)[0]["bytes"], len(body))

    def test_a_multipart_upload_arrives_intact(self):
        payload = (b'--goat\r\nContent-Disposition: form-data; name="file"; filename="goat.bin"\r\n'
                   b'Content-Type: application/octet-stream\r\n\r\n' + bytes(range(256)) * 100 + b'\r\n--goat--\r\n')
        status, _, body, _ = self.rig.request("/upload", method="POST", body=payload,
                                              headers={"Content-Type": "multipart/form-data; boundary=goat"})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["sha256"], hashlib.sha256(payload).hexdigest())

    def test_methods_and_types_outside_the_rule_set_defaults_need_a_signed_change(self):
        """API-01: the shipped defaults refuse these; an owner must permit them."""
        for method, kind, rule in (("PUT", "application/json", 911100), ("DELETE", "application/json", 911100),
                                   ("POST", "application/octet-stream", 920420)):
            with self.subTest(method=method, kind=kind):
                status, headers, _, case = self.rig.request("/items", method=method, body="{}",
                                                            headers={"Content-Type": kind})
                self.assertEqual(status, 403)
                self.assertIn(rule, self.rig.rules(headers["X-Request-Id"]))
                self.assertEqual(self.rig.receipts(case), [])
        local = self.rig.dir / "methods"
        (local / "rules").mkdir(parents=True)
        (local / "rules/methods.conf").write_text(
            "SecAction \"id:900200,phase:1,pass,t:none,nolog,"
            "setvar:'tx.allowed_methods=GET HEAD POST OPTIONS PUT DELETE'\"\n")
        (local / "probes.json").write_text('{"probes": []}')
        folder = self.rig.policy(revision="p-methods", extra=[local])
        self.assertEqual(self.rig.activate(self.sites(), [folder], "r-methods")["result"], "accepted")
        try:
            for method in ("PUT", "DELETE"):
                status, _, _, case = self.rig.request("/items", method=method, body="{}", headers=JSON)
                self.assertEqual(status, 200, method)
                self.assertEqual(self.rig.receipts(case)[0]["method"], method)
        finally:
            self.rig.activate(self.sites(), [self.bundle], "r-restore")

    def test_a_lost_response_is_not_replayed(self):
        status, _, _, case = self.rig.request("/interrupt", method="POST", body="{}", headers=JSON)
        self.assertEqual(status, 502)
        self.assertEqual(len(self.rig.receipts(case)), 1)
        status, _, _, case = self.rig.request("/slow", method="POST", body="{}", headers=JSON)
        self.assertEqual(status, 504)
        self.assertEqual(len(self.rig.receipts(case)), 1)

    def test_only_approved_tls_protocols_are_accepted(self):
        """TLS-01: a positive control first, then a protocol below the approved floor."""
        def negotiate(version):
            context = ssl._create_unverified_context()
            context.set_ciphers("DEFAULT:@SECLEVEL=0")
            context.minimum_version = context.maximum_version = version
            with socket.create_connection(("127.0.0.1", self.rig.url_port), 5) as raw:
                with context.wrap_socket(raw, server_hostname="a.example.test") as tls:
                    return tls.version()

        self.assertEqual(negotiate(ssl.TLSVersion.TLSv1_2), "TLSv1.2")
        self.assertEqual(negotiate(ssl.TLSVersion.TLSv1_3), "TLSv1.3")
        with self.assertRaisesRegex(ssl.SSLError, "PROTOCOL_VERSION|protocol version"):
            negotiate(ssl.TLSVersion.TLSv1_1)

    def test_an_untrusted_origin_chain_reaches_no_origin(self):
        """TLS-01: the right name, signed by an authority the site does not trust."""
        self.rig.authority("other-ca")
        (self.rig.secrets / "trust/other.crt").write_bytes((self.rig.dir / "other-ca.crt").read_bytes())
        sites = self.sites()
        sites[0]["origin"]["trustRef"] = "secret:trust/other"
        self.assertEqual(self.rig.activate(sites, [self.bundle], "r-chain")["result"], "accepted")
        try:
            status, _, _, case = self.rig.request("/")
            self.assertEqual(status, 502)
            self.assertEqual(self.rig.receipts(case), [])
            self.assertEqual(self.rig.request("/", "site-b")[0], 200)
        finally:
            self.rig.activate(self.sites(), [self.bundle], "r-chain-restore")
        self.assertEqual(self.rig.request("/")[0], 200)

    def test_a_download_arrives_intact(self):
        status, headers, body, _ = self.rig.request("/download")
        self.assertEqual(status, 200)
        self.assertEqual(headers["Content-Disposition"], 'attachment; filename="goat.bin"')
        self.assertEqual(hashlib.sha256(body).hexdigest(), hashlib.sha256(bytes(range(256)) * 4096).hexdigest())

    def test_origin_outage_is_not_reported_as_a_block(self):
        self.rig.compose("pause", "origin-a")
        try:
            status, headers, body, _ = self.rig.request("/")
            self.assertIn(status, (502, 504))
            for secret in ("origin-a", "8443", "nginx/"):       # the error page discloses nothing
                self.assertNotIn(secret, body.decode(errors="replace"))
            record = self.rig.last_dispatch(headers)
            self.assertNotEqual(record["upstream"], "")
            self.assertEqual(self.rig.rules(headers["X-Request-Id"]), [])
        finally:
            self.rig.compose("unpause", "origin-a")
            self.rig.wait_ready()
        self.assertEqual(self.rig.request("/")[0], 200)

    def test_origin_identity_and_certificate_replacement(self):
        wrong = [self.rig.site("site-a", origin="origin-b"), self.rig.site("site-b")]
        wrong[0]["origin"]["address"] = "origin-a.example.test"
        self.assertEqual(self.rig.activate(wrong, [self.bundle], "r-wrong")["result"], "accepted")
        status, _, _, case = self.rig.request("/")
        self.assertEqual(status, 502)
        self.assertEqual(self.rig.receipts(case), [])
        self.assertEqual(self.rig.activate(self.sites(), [self.bundle], "r-right")["result"], "accepted")
        self.assertEqual(self.rig.request("/")[0], 200)
        # Replace the public certificate: a bad replacement keeps the old one serving.
        crt = self.rig.secrets / "tls/site-a.crt"
        def served():
            context = ssl._create_unverified_context()
            with socket.create_connection(("127.0.0.1", self.rig.url_port), 5) as raw:
                with context.wrap_socket(raw, server_hostname="a.example.test") as tls:
                    return tls.getpeercert(binary_form=True)

        original = served()
        self.rig.issue(self.rig.secrets / "tls/site-a", "other.example.test")
        refused = self.rig.activate(self.sites(), [self.bundle], "r-badcert")
        self.assertEqual(refused["result"], "rejected")
        self.assertEqual(self.rig.request("/")[0], 200)
        self.assertEqual(served(), original)
        self.rig.issue(self.rig.secrets / "tls/site-a", "a.example.test")
        self.assertEqual(self.rig.activate(self.sites(), [self.bundle], "r-newcert")["result"], "accepted")
        self.assertEqual(self.rig.request("/")[0], 200)
        self.assertEqual(served(), ssl.PEM_cert_to_DER_cert(crt.read_text()))
        self.assertNotEqual(served(), original)


class TrustedProxy(unittest.TestCase):
    """NET-04: only a declared proxy may name the client."""

    def test_a_declared_proxy_supplies_the_client(self):
        rig = Rig("us1-proxy")
        self.addCleanup(rig.stop)
        sites = [rig.site("site-a", proxies=["10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"]), rig.site("site-b")]
        self.assertEqual(rig.activate(sites, [rig.policy()], "r1", expected="none")["result"], "accepted")
        rig.start()
        for site, origin, trusted in (("site-a", "origin-a", True), ("site-b", "origin-b", False)):
            _, headers, _, case = rig.request("/", site, headers={"X-Forwarded-For": "203.0.113.9"})
            seen = rig.receipts(case, origin)[0]["headers"]["X-Forwarded-For"]
            self.assertEqual(seen == "203.0.113.9", trusted, site)
            self.assertEqual(rig.last_dispatch(headers)["client"], seen)


if __name__ == "__main__":
    unittest.main()
