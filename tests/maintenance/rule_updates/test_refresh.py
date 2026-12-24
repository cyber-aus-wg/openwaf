"""T010 (FR-008-03, FR-008-04, RULE-03, VUL-10, INV-11): the refresh entrypoint the timer starts.

The source is a substitute transport that serves a synthetic listing, archive and signature; nothing
contacts a network. The signer key is generated at test time. The clock and sleep are substitutes, so
no case waits. Outcomes, reason codes and dates are written by hand.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TOOLS = ROOT / "tools/maintenance/rule_updates"
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(ROOT / "tests/maintenance/rule_updates"))
import fixturegen  # noqa: E402
import provenance  # noqa: E402
import refresh  # noqa: E402

START = datetime(2026, 12, 24, 0, 0, 0, tzinfo=timezone.utc)
API = "https://api.github.com/repos/coreruleset/coreruleset/releases?per_page=100&page="
DOWNLOAD = "https://github.com/coreruleset/coreruleset/releases/download/"
SETTINGS = json.loads((ROOT / "tests/fixtures/rule-updates/settings/default.json").read_text())


def release(version, *, prerelease=False, draft=False, updated="2026-09-01T00:00:00Z"):
    name = f"coreruleset-{version}-minimal.tar.gz"
    assets = [{"name": n, "size": 10, "updated_at": updated,
               "browser_download_url": f"{DOWNLOAD}v{version}/{n}"} for n in (name, name + ".asc")]
    return {"tag_name": f"v{version}", "draft": draft, "prerelease": prerelease,
            "published_at": "2026-09-01T00:00:00Z", "assets": assets}


class Source:
    """Records every URL asked for. `fail` is a refusal to return for listing requests."""

    def __init__(self, releases, files=None):
        self.releases, self.files, self.calls, self.fail = releases, files or {}, [], []

    def __call__(self, url):
        self.calls.append(url)
        if url.startswith(API):
            if self.fail:
                return dict(self.fail.pop(0))
            page = int(url[len(API):])
            body = json.dumps(self.releases[(page - 1) * 100:page * 100]).encode()
        else:
            body = self.files[url.rsplit("/", 1)[1]]
        return {"ok": True, "reason": None, "chain": [url], "body": body, "contentLength": len(body)}

    def downloads(self):
        return [u for u in self.calls if not u.startswith(API)]


class Base(unittest.TestCase):
    def setUp(self):
        self.work = Path(tempfile.mkdtemp(prefix="openwaf-008-refresh-"))
        self.addCleanup(shutil.rmtree, self.work, ignore_errors=True)
        self.state = self.work / "state"
        self.now = START
        self.slept = []
        self.config = {"schemaVersion": "1.0.0", "settings": json.loads(json.dumps(SETTINGS)),
                       "assetName": "coreruleset-{version}-minimal.tar.gz",
                       "branches": [{"branch": "4.25", "track": "lts", "supportUntil": "2027-07-01",
                                     "engineMinimum": "3.0.14"}]}

    def sleep(self, seconds):
        self.slept.append(seconds)
        self.now += timedelta(seconds=seconds)

    def run_refresh(self, source):
        path = self.work / "rule-updates.json"
        path.write_text(json.dumps(self.config))
        return refresh.main(["refresh", str(path), str(self.state)], transport=source,
                            clock=lambda: self.now, sleep=self.sleep)

    def status(self):
        return json.loads((self.state / "status.json").read_text())


class Listing(Base):
    def test_successful_refresh_records_selection_and_next_check(self):
        source = Source([release("4.25.1"), release("4.25.2"), release("4.26.0"),
                         release("4.25.3-rc1", prerelease=True)])
        code = self.run_refresh(source)
        status = self.status()
        self.assertEqual(status["lastSuccessAt"], "2026-12-24T00:00:00Z")
        self.assertEqual(status["nextRefreshAt"], "2026-12-24T06:00:00Z")
        self.assertEqual(status["freshness"], "current")
        self.assertEqual(status["available"], "4.25.2")
        self.assertIn("MIGRATION_REQUIRED:4.26.0", status["notices"])
        self.assertEqual(source.calls[0], API + "1")
        self.assertEqual(code, 1)  # no trust reference is provisioned, so the candidate is blocked

    def test_no_download_and_no_stage_without_a_trust_reference(self):
        source = Source([release("4.25.2")])
        self.run_refresh(source)
        self.assertEqual(self.status()["candidate"],
                         {"version": "4.25.2", "state": "Blocked", "reason": "TRUST_NOT_PROVISIONED"})
        self.assertEqual(source.downloads(), [])
        self.assertFalse((self.state / "staged").exists())

    def test_pagination_reads_every_page(self):
        source = Source([release(f"3.3.{n}") for n in range(100)] + [release("4.25.2")])
        self.run_refresh(source)
        self.assertEqual(source.calls[:2], [API + "1", API + "2"])
        self.assertEqual(self.status()["available"], "4.25.2")

    def test_a_timer_that_fires_slightly_early_still_refreshes(self):
        source = Source([release("4.25.2")])
        self.run_refresh(source)
        self.now = START + timedelta(hours=6) - timedelta(seconds=5)
        self.run_refresh(source)
        self.assertEqual(self.status()["lastSuccessAt"], "2026-12-24T05:59:55Z")

    def test_a_second_run_inside_the_interval_makes_no_call(self):
        source = Source([release("4.25.2")])
        self.run_refresh(source)
        self.now = START + timedelta(hours=1)
        self.run_refresh(source)
        self.assertEqual(source.calls, [API + "1"])

    def test_disconnected_makes_no_call_and_still_reports_age(self):
        source = Source([release("4.25.2")])
        self.run_refresh(source)
        self.config["settings"]["connection"] = "disconnected"
        self.now = START + timedelta(hours=25)
        code = self.run_refresh(source)
        self.assertEqual(source.calls, [API + "1"])
        self.assertEqual(self.status()["freshness"], "incomplete")
        self.assertEqual(self.status()["evidenceAgeSeconds"], 90000)
        self.assertEqual(code, 1)


class Failure(Base):
    def test_outage_retries_with_backoff_and_never_advances_success(self):
        source = Source([release("4.25.2")])
        source.fail = [{"ok": False, "reason": "TRANSFER_FAILED", "body": b""}] * 50
        code = self.run_refresh(source)
        status = self.status()
        self.assertEqual(code, 1)
        self.assertIsNone(status["lastSuccessAt"])
        self.assertEqual(status["lastError"], "TRANSFER_FAILED")
        self.assertEqual(status["freshness"], "never-synchronised")
        self.assertGreaterEqual(len(source.calls), 3)
        self.assertGreaterEqual(self.slept[0], 60)
        self.assertEqual(self.slept, sorted(self.slept))
        self.assertLessEqual(sum(self.slept), 900)

    def test_retry_recovers_inside_the_same_run(self):
        source = Source([release("4.25.2")])
        source.fail = [{"ok": False, "reason": "TRANSFER_FAILED", "body": b""}]
        self.run_refresh(source)
        self.assertIsNone(self.status()["lastError"])
        self.assertEqual(len(source.calls), 2)

    def test_long_retry_after_is_honoured_without_waiting(self):
        source = Source([release("4.25.2")])
        source.fail = [{"ok": False, "reason": "RATE_LIMITED", "retryAfterSeconds": 3600, "body": b""}]
        self.run_refresh(source)
        self.assertEqual(self.slept, [])
        self.assertEqual(self.status()["lastError"], "RATE_LIMITED")
        self.now = START + timedelta(minutes=59)
        self.run_refresh(source)
        self.assertEqual(len(source.calls), 1)

    def test_unapproved_redirect_and_malformed_listing_are_failures(self):
        for fault, reason in (({"ok": True, "chain": [API + "1", "https://mirror.test.invalid/x"],
                                "body": b"[]", "contentLength": 2}, "REDIRECT_REFUSED"),
                              ({"ok": True, "chain": [API + "1"], "body": b"{", "contentLength": 1},
                               "LISTING_INVALID")):
            with self.subTest(reason):
                shutil.rmtree(self.state, ignore_errors=True)
                source = Source([])
                source.fail = [fault] * 50
                self.assertEqual(self.run_refresh(source), 1)
                self.assertEqual(self.status()["lastError"], reason)


class Configuration(Base):
    def test_unknown_keys_and_slow_schedules_are_refused_before_any_call(self):
        for change in (lambda c: c.update(sourceUrl="https://mirror.test.invalid/"),
                       lambda c: c["settings"].update(connection="sometimes"),
                       lambda c: c["settings"]["schedule"].update(catalogueRefreshHours=12),
                       lambda c: c.pop("branches")):
            self.setUp()
            change(self.config)
            source = Source([release("4.25.2")])
            self.assertEqual(self.run_refresh(source), 2)
            self.assertEqual(source.calls, [])

    def test_the_unit_invocation_runs_under_isolated_python(self):
        path = self.work / "rule-updates.json"
        self.config["settings"]["connection"] = "disconnected"
        path.write_text(json.dumps(self.config))
        done = subprocess.run([sys.executable, "-I", str(TOOLS / "refresh.py"), "refresh", str(path),
                               str(self.state)], capture_output=True, text=True, cwd="/")
        self.assertEqual(done.returncode, 1, done.stderr)  # never synchronised
        self.assertEqual(self.status()["freshness"], "never-synchronised")


class SupportWarnings(unittest.TestCase):
    def warnings(self, day):
        branches = [{"branch": "4.25", "supportUntil": "2027-07-01"}]
        return refresh.support_warnings(branches, "4.25", datetime.fromisoformat(day + "T00:00:00+00:00"))

    def test_ninety_and_thirty_day_boundaries(self):
        self.assertEqual(self.warnings("2027-04-01"), [])                       # 91 days
        self.assertEqual(self.warnings("2027-04-02"), ["SUPPORT_ENDS_WITHIN_90_DAYS"])
        self.assertEqual(self.warnings("2027-05-31"), ["SUPPORT_ENDS_WITHIN_90_DAYS"])   # 31 days
        self.assertEqual(self.warnings("2027-06-01"), ["SUPPORT_ENDS_WITHIN_30_DAYS"])
        self.assertEqual(self.warnings("2027-07-02"), ["SUPPORT_ENDED"])

    def test_an_unknown_support_date_is_reported(self):
        self.assertEqual(refresh.support_warnings([], "4.25", START), ["SUPPORT_DATE_UNKNOWN"])


class Gates(Base):
    """A newly eligible release is processed through provenance and staging and then held."""

    @classmethod
    def setUpClass(cls):
        cls.keys = Path(tempfile.mkdtemp(prefix="openwaf-008-refresh-key-"))
        cls.fpr = fixturegen.gpg_key(cls.keys / "home")
        archive = cls.keys / "a.tar.gz"
        cls.digest = fixturegen.build_archive(archive)
        cls.archive = archive.read_bytes()
        cls.signature = fixturegen.gpg_sign(cls.keys / "home", archive, cls.fpr, cls.keys / "a.asc").read_bytes()
        with open(cls.keys / "pinned.gpg", "wb") as handle:
            subprocess.run(["gpg", "--homedir", str(cls.keys / "home"), "--batch", "--export", cls.fpr],
                           check=True, stdout=handle)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.keys, ignore_errors=True)

    def provisioned(self, archive=None):
        self.config["trust"] = {"keyring": str(self.keys / "pinned.gpg"), "fingerprint": self.fpr}
        self.config["bounds"] = {"bytes": 100000, "entries": 100, "expandedBytes": 100000, "seconds": 120}
        name = "coreruleset-4.25.2-minimal.tar.gz"
        return Source([release("4.25.2")],
                      {name: archive or self.archive, name + ".asc": self.signature})

    def test_eligible_release_is_verified_staged_and_held_pending_approval(self):
        source = self.provisioned()
        self.assertEqual(self.run_refresh(source), 0)
        candidate = self.status()["candidate"]
        self.assertEqual(candidate["state"], "PendingApproval")
        self.assertEqual(candidate["digest"], self.digest)
        self.assertEqual(candidate["signer"], self.fpr)
        self.assertEqual(candidate["gates"], {"provenance": "passed", "staging": "passed",
                                              "composition": "not-run", "replica": "not-run",
                                              "approval": "pending"})
        self.assertTrue((self.state / "staged/4.25.2/rules/REQUEST-901-INITIALIZATION.conf").exists())
        self.assertFalse((self.state / "active.json").exists())
        self.now = START + timedelta(hours=6)
        self.run_refresh(source)
        self.assertEqual(len(source.downloads()), 2)

    def test_altered_bytes_are_rejected_before_extraction_and_not_fetched_again(self):
        source = self.provisioned(archive=self.archive + b"x")
        self.assertEqual(self.run_refresh(source), 1)
        self.assertEqual(self.status()["candidate"]["state"], "Rejected")
        self.assertEqual(self.status()["candidate"]["reason"], "SIGNATURE_INVALID")
        self.assertFalse((self.state / "staged").exists())
        self.assertEqual(list((self.state / "incoming").rglob("*.tar.gz")), [])
        self.now = START + timedelta(hours=6)
        self.run_refresh(source)
        self.assertEqual(len(source.downloads()), 2)


    def test_a_site_switched_to_disconnected_downloads_nothing_from_the_cached_listing(self):
        source = Source([release("4.25.2")])
        self.run_refresh(source)                                   # caches the listing; no trust yet
        later = self.provisioned()
        self.config["settings"]["connection"] = "disconnected"
        self.run_refresh(later)
        self.assertEqual(later.calls, [])
        self.assertEqual(self.status()["candidate"]["reason"], "IMPORT_REQUIRED")

    def test_a_missing_keyring_blocks_and_does_not_reject_the_release(self):
        source = self.provisioned()
        self.config["trust"]["keyring"] = str(self.work / "absent.gpg")
        self.run_refresh(source)
        self.assertEqual(self.status()["candidate"]["reason"], "TRUST_NOT_PROVISIONED")
        self.assertEqual(source.downloads(), [])
        self.provisioned()                                          # the keyring is put in place
        self.now = START + timedelta(hours=6)
        self.run_refresh(source)
        self.assertEqual(self.status()["candidate"]["state"], "PendingApproval")


class RateLimitOverHttps(unittest.TestCase):
    def test_https_get_reports_retry_after(self):
        import http.server
        import ssl
        import threading

        work = Path(tempfile.mkdtemp(prefix="openwaf-008-https-"))
        self.addCleanup(shutil.rmtree, work, ignore_errors=True)
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
                        "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost",
                        "-keyout", str(work / "k"), "-out", str(work / "c")], check=True, capture_output=True)

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(429)
                self.send_header("Retry-After", "120")
                self.end_headers()

            def log_message(self, *args):
                pass

        server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(work / "c", work / "k")
        server.socket = context.wrap_socket(server.socket, server_side=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        result = provenance.https_get(f"https://localhost:{server.server_port}/", cafile=str(work / "c"))
        self.assertEqual((result["reason"], result.get("retryAfterSeconds")), ("RATE_LIMITED", 120))


if __name__ == "__main__":
    unittest.main()
