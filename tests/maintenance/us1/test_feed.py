"""US1 advisory refresh: FR-005-01, VUL-10, TEST-VUL-10, MAINT-01. Fake feeds, controlled clock."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/assessment"))
import assessment as a  # noqa: E402
import feed  # noqa: E402

NOW = "2026-12-22T06:00:00Z"
ADVISORY = {"id": "CVE-0000-0001", "component": "zlib", "affected": ["1.0"], "severity": "critical",
            "exploit": False, "releasedAt": "2026-12-21T00:00:00Z", "fixAvailable": True}


def keypair(folder):
    private = folder / "synthetic.key"
    subprocess.run(["openssl", "genpkey", "-algorithm", "ed25519", "-out", str(private)],
                   check=True, capture_output=True)
    public = subprocess.run(["openssl", "pkey", "-in", str(private), "-pubout"], check=True,
                            capture_output=True, text=True).stdout
    return private, public


def publish(mirror, private, raw=None, **changes):
    """Write a synthetic signed offline mirror."""
    mirror.mkdir(exist_ok=True)
    body = raw or {"source": "fixture-advisories", "publishedAt": "2026-12-22T05:00:00Z",
                   "expiresAt": "2026-12-29T00:00:00Z", "advisories": [ADVISORY], **changes}
    data = mirror / feed.DATA
    data.write_text(json.dumps(body))
    subprocess.run(["openssl", "pkeyutl", "-sign", "-inkey", str(private), "-rawin", "-in", str(data),
                    "-out", str(mirror / feed.SIGNATURE)], check=True, capture_output=True)


class Feed(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.private, public = keypair(self.dir)
        self.mirror = self.dir / "mirror"
        self.source = {"source": "fixture-advisories", "location": str(self.mirror), "publicKey": public}
        publish(self.mirror, self.private)

    def refresh(self, now=NOW, **k):
        return feed.refresh(self.source, self.dir / "state", now, scanner=lambda: "0.77.0", **k)

    def test_success_records_provenance(self):
        state = self.refresh()
        self.assertEqual(
            {k: state[k] for k in ("source", "publishedAt", "lastSuccessAt", "scannerVersion", "lastError")},
            {"source": "fixture-advisories", "publishedAt": "2026-12-22T05:00:00Z", "lastSuccessAt": NOW,
             "scannerVersion": "0.77.0", "lastError": None})
        self.assertRegex(state["feedSha256"], "^sha256:[0-9a-f]{64}$")
        self.assertEqual(feed.load(self.source, self.dir / "state"), (state, [ADVISORY]))

    def test_every_defect_is_flagged_at_once_and_keeps_the_last_good_feed(self):
        good = self.refresh()
        other = self.dir / "other"
        other.mkdir()
        stranger, _ = keypair(other)
        cases = (("UNREACHABLE", lambda: (self.mirror / feed.DATA).unlink()),
                 ("BAD_SIGNATURE", lambda: publish(self.mirror, stranger)),
                 ("WRONG_SOURCE", lambda: publish(self.mirror, self.private, source="someone-else")),
                 ("OLDER_THAN_CURRENT", lambda: publish(self.mirror, self.private,
                                                        publishedAt="2026-12-21T00:00:00Z")),
                 ("PUBLISHED_IN_FUTURE", lambda: publish(self.mirror, self.private,
                                                         publishedAt="2026-12-23T00:00:00Z")),
                 ("EXPIRED", lambda: publish(self.mirror, self.private, expiresAt=NOW)),
                 ("SCHEMA", lambda: publish(self.mirror, self.private, advisories=[{"id": "x"}])))
        for code, damage in cases:
            with self.subTest(code):
                publish(self.mirror, self.private)
                damage()
                state = self.refresh("2026-12-22T12:00:00Z")
                self.assertEqual((state["lastError"], state["lastSuccessAt"], state["feedSha256"]),
                                 (code, NOW, good["feedSha256"]))
                self.assertEqual(feed.load(self.source, self.dir / "state")[1], [ADVISORY])

    def test_a_signed_newer_feed_that_cannot_be_processed_is_unprocessed(self):
        self.refresh()
        publish(self.mirror, self.private, publishedAt="2026-12-22T05:30:00Z", advisories="broken")
        self.assertTrue(self.refresh()["newerUnprocessed"])
        publish(self.mirror, self.private, publishedAt="2026-12-22T05:45:00Z")
        self.assertFalse(self.refresh()["newerUnprocessed"])

    def test_a_first_failure_is_never_clean(self):
        (self.mirror / feed.SIGNATURE).unlink()
        state = self.refresh()
        self.assertEqual((state["lastSuccessAt"], state["lastError"]), (None, "UNREACHABLE"))
        self.assertFalse(a.coverage({}, [], state, [], NOW)["clean"])

    def test_upstream_is_https_only(self):
        self.source["location"] = "http://advisories.invalid/feed"
        self.assertEqual(self.refresh()["lastError"], "INSECURE_LOCATION")

    def test_command_fails_so_the_job_retries(self):
        sources = self.dir / "sources.json"
        sources.write_text(json.dumps({"sources": [self.source]}))
        publish(self.mirror, self.private, publishedAt="2020-01-01T00:00:00Z", expiresAt="2099-01-01T00:00:00Z")
        run = lambda: subprocess.run([sys.executable, "-I", feed.__file__, "refresh", str(sources),
                                      str(self.dir / "state")], capture_output=True, text=True)
        self.assertEqual(run().returncode, 0, run().stderr)
        (self.mirror / feed.DATA).unlink()
        self.assertEqual(run().returncode, 1)
        sources.write_text(json.dumps({"sources": []}))
        self.assertEqual(run().returncode, 2)


class ScannerDatabase(unittest.TestCase):
    """The Trivy database is refreshed with the feeds, from the configured repository only."""
    CONFIG = {"repository": "registry.invalid/trivy-db:2", "javaRepository": "registry.invalid/trivy-java-db:1"}

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name)
        self.calls = []

    def update(self, now=NOW, config=None, fail=False, updated="2026-12-22T01:00:00.5Z"):
        def execute(command):
            self.calls.append(command)
            if "--version" in command:
                return json.dumps({"Version": "0.77.0", "VulnerabilityDB": {"UpdatedAt": updated}})
            if fail:
                raise subprocess.CalledProcessError(1, command)
            return ""
        return feed.scanner_database(config or self.CONFIG, self.state, now, execute)

    def test_downloads_both_databases_from_the_approved_repositories(self):
        state = self.update()
        self.assertEqual((state["lastSuccessAt"], state["updatedAt"], state["lastError"]),
                         (NOW, "2026-12-22T01:00:00Z", None))
        self.assertEqual(self.calls[:2], [
            ["trivy", "image", "--quiet", "--download-db-only", "--db-repository", self.CONFIG["repository"]],
            ["trivy", "image", "--quiet", "--download-java-db-only", "--java-db-repository",
             self.CONFIG["javaRepository"]]])
        self.assertEqual(json.loads((self.state / "scanner-db.json").read_text()), state)

    def test_a_failed_download_keeps_the_last_success(self):
        self.update()
        state = self.update("2026-12-22T12:00:00Z", fail=True)
        self.assertEqual((state["lastError"], state["lastSuccessAt"]), ("DOWNLOAD_FAILED", NOW))

    def test_a_download_that_leaves_old_data_is_flagged(self):
        state = self.update(updated="2026-12-20T00:00:00Z")
        self.assertEqual((state["lastError"], state["lastSuccessAt"]), ("DATABASE_STALE", None))

    def test_no_repository_is_never_guessed(self):
        state = self.update(config={"javaRepository": "registry.invalid/trivy-java-db:1"})
        self.assertEqual((state["lastError"], self.calls), ("NO_REPOSITORY", []))

    def test_command_updates_the_database_and_fails_when_it_cannot(self):
        fake = self.state / "bin/trivy"
        fake.parent.mkdir()
        fake.write_text(f"#!{sys.executable}\n"
                        "import json, sys\n"
                        "if '--version' in sys.argv:\n"
                        "    print(json.dumps({'Version': '0.77.0', 'VulnerabilityDB': "
                        "{'UpdatedAt': '2099-01-01T00:00:00Z'}}))\n"
                        "elif 'registry.invalid/broken' in sys.argv:\n"
                        "    sys.exit(1)\n")
        fake.chmod(0o755)
        private, public = keypair(self.state)
        publish(self.state / "mirror", private, publishedAt="2020-01-01T00:00:00Z",
                expiresAt="2099-01-01T00:00:00Z")
        sources = self.state / "sources.json"
        environment = {**os.environ, "PATH": f"{fake.parent}{os.pathsep}{os.environ['PATH']}"}

        def run(repository):
            sources.write_text(json.dumps({"scannerDatabase": {"repository": repository}, "sources": [
                {"source": "fixture-advisories", "location": str(self.state / "mirror"), "publicKey": public}]}))
            return subprocess.run([sys.executable, "-I", feed.__file__, "refresh", str(sources),
                                   str(self.state / "out")], capture_output=True, text=True, env=environment)

        self.assertEqual(run("registry.invalid/trivy-db:2").returncode, 0)
        self.assertEqual(run("registry.invalid/broken").returncode, 1)


if __name__ == "__main__":
    unittest.main()
