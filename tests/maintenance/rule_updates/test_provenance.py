"""T012 (RULE-04, FR-008-04): provenance of a rule release, decided before any extraction.

Keys are generated at test time into temporary GNUPGHOME folders and never committed. The
archive is built from the inert members in fixturegen.py; its digest is the independently
recorded value in tests/fixtures/rule-updates/archive/expected.json. Nothing contacts a network:
redirect checks are applied to recorded URL chains. Reason codes below are written by hand from
spec.md RULE-04 and review.md H-13.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/rule_updates"))
sys.path.insert(0, str(ROOT / "tests/maintenance/rule_updates"))
import provenance  # noqa: E402
import fixturegen  # noqa: E402

EXPECTED = json.loads((ROOT / "tests/fixtures/rule-updates/archive/expected.json").read_text())
RELEASE = "https://github.com/coreruleset/coreruleset/releases/download/v4.25.2/coreruleset-4.25.2.tar.gz"
ASSET = "https://objects.githubusercontent.com/github-production-release-asset/synthetic"


def export(home, fingerprint, target):
    with open(target, "wb") as handle:
        subprocess.run(["gpg", "--homedir", str(home), "--batch", "--export", fingerprint],
                       check=True, stdout=handle)
    return Path(target)


class Provenance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = Path(tempfile.mkdtemp(prefix="openwaf-008-t012-"))
        cls.home = cls.work / "signer"
        cls.fpr = fixturegen.gpg_key(cls.home)
        cls.archive = cls.work / "release.tar.gz"
        cls.digest = fixturegen.build_archive(cls.archive)
        cls.signature = fixturegen.gpg_sign(cls.home, cls.archive, cls.fpr, cls.work / "release.tar.gz.asc")
        cls.keyring = export(cls.home, cls.fpr, cls.work / "pinned.gpg")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work, ignore_errors=True)

    def verify(self, archive=None, signature=None, keyring=None, fpr=None, digest=None):
        return provenance.verify(archive or self.archive, signature or self.signature,
                                 keyring or self.keyring, fpr or self.fpr, digest or self.digest)

    def test_positive_control_the_genuine_release_is_accepted(self):
        result = self.verify()
        self.assertEqual(result["reason"], None)
        self.assertTrue(result["ok"])
        self.assertEqual(result["signer"], self.fpr)
        self.assertEqual(result["digest"], EXPECTED["sha256"])

    def test_substituted_bytes_under_the_same_signature_are_refused_before_extraction(self):
        other = self.work / "substituted.tar.gz"
        fixturegen.build_archive(other, {**fixturegen.MEMBERS, "LICENSE": "Substituted text.\n"})
        result = self.verify(archive=other)
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "SIGNATURE_INVALID")

    def test_a_truncated_download_is_refused(self):
        cut = self.work / "truncated.tar.gz"
        cut.write_bytes(self.archive.read_bytes()[: len(self.archive.read_bytes()) // 2])
        result = self.verify(archive=cut)
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "SIGNATURE_INVALID")

    def test_a_signature_by_another_key_is_refused_as_an_unknown_signer(self):
        other_home = self.work / "other"
        other_fpr = fixturegen.gpg_key(other_home, identity="Other synthetic signer <other@test.invalid>")
        other_sig = fixturegen.gpg_sign(other_home, self.archive, other_fpr, self.work / "other.asc")
        result = self.verify(signature=other_sig)
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "UNKNOWN_SIGNER")

    def test_an_expired_key_is_refused(self):
        home = self.work / "expired"
        fpr = fixturegen.gpg_key(home, identity="Expired synthetic <expired@test.invalid>",
                                 faked_time="20200101T000000", expire="30d")
        sig = fixturegen.gpg_sign(home, self.archive, fpr, self.work / "expired.asc", faked_time="20200102T000000")
        keyring = export(home, fpr, self.work / "expired.gpg")
        result = self.verify(signature=sig, keyring=keyring, fpr=fpr)
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "KEY_EXPIRED")

    def test_a_revoked_key_is_refused(self):
        home = self.work / "revoked"
        fpr = fixturegen.gpg_key(home, identity="Revoked synthetic <revoked@test.invalid>")
        sig = fixturegen.gpg_sign(home, self.archive, fpr, self.work / "revoked.asc")
        revocation = fixturegen.gpg_revocation(home, fpr, self.work)
        fixturegen.gpg_import(home, revocation)
        keyring = export(home, fpr, self.work / "revoked.gpg")
        result = self.verify(signature=sig, keyring=keyring, fpr=fpr)
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "KEY_REVOKED")

    def test_a_valid_signature_from_a_different_pinned_fingerprint_is_a_signer_mismatch(self):
        result = self.verify(fpr="0" * 40)
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "SIGNER_MISMATCH")

    def test_a_content_digest_that_differs_from_the_approved_one_is_refused(self):
        result = self.verify(digest="sha256:" + "0" * 64)
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "DIGEST_MISMATCH")

    def test_an_unexpected_redirect_is_refused(self):
        self.assertTrue(provenance.check_redirect([RELEASE, ASSET])["ok"], "positive control: approved asset host")
        result = provenance.check_redirect([RELEASE, "https://attacker.example/coreruleset.tar.gz"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "REDIRECT_REFUSED")

    def test_an_unapproved_origin_is_refused_before_any_download(self):
        result = provenance.check_redirect(["https://example.invalid/coreruleset.tar.gz"])
        self.assertEqual(result["reason"], "UNAPPROVED_SOURCE")

    def test_admission_does_not_extract_a_refused_archive(self):
        calls = []
        other = self.work / "substituted-admit.tar.gz"
        fixturegen.build_archive(other, {**fixturegen.MEMBERS, "LICENSE": "Changed.\n"})
        result = provenance.admit(other, self.signature, self.keyring, self.fpr, self.digest,
                                  extract=lambda path: calls.append(path))
        self.assertFalse(result["ok"])
        self.assertEqual(calls, [], "no extraction on a provenance failure")

    def test_admission_extracts_a_verified_archive_exactly_once(self):
        calls = []
        result = provenance.admit(self.archive, self.signature, self.keyring, self.fpr, self.digest,
                                  extract=lambda path: calls.append(path))
        self.assertTrue(result["ok"], "positive control")
        self.assertEqual(calls, [self.archive])


class Fetch(unittest.TestCase):
    """T013 (FR-008-04): exact bytes from approved sources over verified HTTPS, and offline import
    through the same verifier. The online transport is a local substitute in every test except the
    TLS case, which uses a throw-away self-signed certificate created at test time."""

    @classmethod
    def setUpClass(cls):
        cls.work = Path(tempfile.mkdtemp(prefix="openwaf-008-t013-"))
        cls.home = cls.work / "signer"
        cls.fpr = fixturegen.gpg_key(cls.home)
        cls.archive = cls.work / "release.tar.gz"
        cls.digest = fixturegen.build_archive(cls.archive)
        cls.signature = fixturegen.gpg_sign(cls.home, cls.archive, cls.fpr, cls.work / "release.tar.gz.asc")
        cls.keyring = export(cls.home, cls.fpr, cls.work / "pinned.gpg")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work, ignore_errors=True)

    def substitute(self, chain, body, length=None):
        def transport(url):
            return {"chain": chain, "body": body, "contentLength": len(body) if length is None else length}
        return transport

    def test_online_and_offline_identical_bytes_give_identical_verdicts(self):
        data = self.archive.read_bytes()
        online = provenance.fetch(RELEASE, self.work / "online.tar.gz",
                                  transport=self.substitute([RELEASE, ASSET], data))
        self.assertTrue(online["ok"], "positive control: the approved chain is accepted")
        offline_copy = self.work / "offline.tar.gz"
        offline_copy.write_bytes(data)
        offline = provenance.verify(offline_copy, self.signature, self.keyring, self.fpr, self.digest)
        online_verdict = provenance.verify(self.work / "online.tar.gz", self.signature, self.keyring,
                                           self.fpr, self.digest)
        self.assertTrue(online_verdict["ok"])
        self.assertEqual(online_verdict["signer"], offline["signer"])
        self.assertEqual(online_verdict["digest"], offline["digest"])
        self.assertEqual(online["digest"], offline["digest"])

    def test_an_unexpected_redirect_is_refused_and_nothing_is_written(self):
        target = self.work / "redirected.tar.gz"
        result = provenance.fetch(RELEASE, target, transport=self.substitute(
            [RELEASE, "https://attacker.example/x.tar.gz"], self.archive.read_bytes()))
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "REDIRECT_REFUSED")
        self.assertFalse(target.exists())

    def test_a_truncated_body_is_refused_and_nothing_is_written(self):
        target = self.work / "short.tar.gz"
        data = self.archive.read_bytes()
        result = provenance.fetch(RELEASE, target, transport=self.substitute(
            [RELEASE, ASSET], data[: len(data) // 2], length=len(data)))
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "TRUNCATED")
        self.assertFalse(target.exists())

    def test_an_unapproved_origin_is_refused_before_any_transfer(self):
        calls = []

        def transport(url):
            calls.append(url)
            return {"chain": [url], "body": b"", "contentLength": 0}

        result = provenance.fetch("https://example.invalid/x.tar.gz", self.work / "no.tar.gz", transport=transport)
        self.assertEqual(result["reason"], "UNAPPROVED_SOURCE")
        self.assertEqual(calls, [], "no transfer to an unapproved origin")

    def test_the_https_transport_refuses_an_untrusted_certificate(self):
        server, base = self.tls_server()
        try:
            result = provenance.https_get(base + "/release.tar.gz")
            self.assertFalse(result["ok"])
            self.assertEqual(result["reason"], "TLS_FAILED")
        finally:
            server.shutdown()

    def test_the_https_transport_accepts_the_same_server_when_its_certificate_is_trusted(self):
        server, base = self.tls_server()
        try:
            result = provenance.https_get(base + "/release.tar.gz", cafile=self.cert)
            self.assertTrue(result["ok"], "positive control: a trusted certificate is accepted")
            self.assertEqual(len(result["body"]), self.archive.stat().st_size)
        finally:
            server.shutdown()

    def tls_server(self):
        import http.server
        import ssl
        import threading
        if not hasattr(self, "cert"):
            key, cert = self.work / "tls.key", self.work / "tls.crt"
            subprocess.run(["openssl", "req", "-x509", "-newkey", "ed25519", "-nodes", "-keyout", str(key),
                            "-out", str(cert), "-subj", "/CN=localhost", "-days", "1",
                            "-addext", "subjectAltName=DNS:localhost"], check=True, capture_output=True)
            self.cert, self.key = cert, key
        data = self.archive.read_bytes()

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(str(self.cert), str(self.key))
        server.socket = context.wrap_socket(server.socket, server_side=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        return server, f"https://localhost:{server.server_address[1]}"


if __name__ == "__main__":
    unittest.main()
