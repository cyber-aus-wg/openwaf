"""R5 guards: the identity reader is read-only, offline and allow-listed (FR-004-02; LOG-10; review H-18).

Owner confirmed R5 on 2026-12-23 (review.md Q12). These tests keep it that way. Each
one fails if the reader could write the producer's database, reach a network, read a
column or table it does not name, or see a mount other than the read-only one.
"""
import json
import os
import secrets
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools"), str(ROOT / "deploy/monitoring/adapter"),
                str(ROOT / "deploy/appliance")]
import compose_policy  # noqa: E402
import identity  # noqa: E402
import rig  # noqa: E402

ALLOWED_COLUMNS = {"id", "time", "successful", "banned", "username", "auth_type", "remote_ip"}
ALLOWED_EVENT_FIELDS = {"schemaVersion", "eventId", "correlationId", "time", "source", "kind", "actor",
                        "target", "action", "result", "activeRevision", "asset", "reason"}
WRITE = "attempt to write a readonly database"


def database(path, extra=None):
    """The shipped sign-in table, plus anything a richer producer schema might add."""
    rows = json.loads((HERE / "fixtures/valid/identity-rows.json").read_text())
    columns = rows["columns"] + ([] if extra is None else extra["columns"])
    with sqlite3.connect(path) as db:
        db.execute(f"CREATE TABLE authentication_logs ({','.join(columns)})")
        for row in rows["rows"]:
            db.execute(f"INSERT INTO authentication_logs ({','.join(rows['columns'])}) "
                       f"VALUES ({','.join('?' * len(row))})", row)
        if extra is not None:
            for statement, values in extra["statements"]:
                db.execute(statement, values)
    db.close()


class Reader(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Path(folder.name, "db.sqlite3")
        self.out = Path(folder.name, "out")
        self.out.mkdir()
        self.config = Path(folder.name, "configuration.yml")
        self.config.write_text("synthetic\n")

    def step(self):
        return identity.Adapter(self.db, self.config, self.out).step()

    def events(self):
        path = self.out / "identity.log"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

    def test_the_reader_cannot_write_the_producer_database(self):
        database(self.db)
        attempts = []
        real_connect = identity.sqlite3.connect

        def probing(*args, **kwargs):
            db = real_connect(*args, **kwargs)  # the connection the adapter itself receives
            for statement in ("DELETE FROM authentication_logs",
                              "UPDATE authentication_logs SET banned = 1",
                              "INSERT INTO authentication_logs (id) VALUES (99)"):
                try:
                    db.execute(statement)
                    attempts.append("written")
                except sqlite3.OperationalError as error:
                    attempts.append(str(error))
            return db

        with mock.patch.object(identity.sqlite3, "connect", probing):
            self.assertTrue(self.step())
        self.assertEqual(attempts, [WRITE, WRITE, WRITE])
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM authentication_logs").fetchone(), (5,))

    def test_the_reader_selects_only_the_named_columns_of_the_sign_in_table(self):
        database(self.db)
        statements = []
        real_connect = identity.sqlite3.connect

        class Recording:
            def __init__(self, db):
                self.db = db

            def execute(self, statement, *args):
                statements.append(statement)
                return self.db.execute(statement, *args)

            def close(self):
                self.db.close()

        with mock.patch.object(identity.sqlite3, "connect", lambda *a, **k: Recording(real_connect(*a, **k))):
            self.assertTrue(self.step())
        self.assertEqual(len(statements), 1)
        select = statements[0]
        head, tail = select.split(" FROM ", 1)
        columns = {c.strip() for c in head.removeprefix("SELECT ").split(",")}
        self.assertEqual(columns, ALLOWED_COLUMNS)
        self.assertEqual(tail.split()[0], "authentication_logs")

    def test_columns_and_tables_the_reader_does_not_name_never_reach_an_event(self):
        secret = "SECRETCANARY-" + secrets.token_hex(8)
        extra = {"columns": ["totp_secret TEXT"],
                 "statements": [("INSERT INTO authentication_logs (id, time, successful, banned, username, "
                                 "auth_type, remote_ip, totp_secret, request_uri) VALUES "
                                 "(9,'2026-12-22 00:00:09+00:00',1,0,'admin-a','1FA','192.0.2.7',?,?)",
                                 (secret, "https://x/?token=" + secret))]}
        database(self.db, extra)
        with sqlite3.connect(self.db) as db:
            db.execute("CREATE TABLE identity_secrets (name TEXT, value TEXT)")
            db.execute("INSERT INTO identity_secrets VALUES ('storage_key', ?)", (secret,))
        db.close()
        self.assertTrue(self.step())
        events = self.events()
        self.assertEqual(len(events), 6)
        for event in events:
            self.assertEqual(set(event), ALLOWED_EVENT_FIELDS, "an event carries a field the reader does not name")
        self.assertNotIn(secret, json.dumps(events))
        self.assertNotIn(secret, (self.out / "identity.state").read_text())


class Container(unittest.TestCase):
    """The shipped fragment: the reader's mounts and network, rendered and running."""

    def test_the_fragment_mounts_the_sign_in_store_read_only_and_has_no_network(self):
        env = {"OPENWAF_SITE": "/srv/openwaf", "OPENWAF_ROOT": "/srv/openwaf",
               "OPENWAF_EXPORTER_IMAGE": "openwaf/exporter@sha256:" + "a" * 64,
               "PRODUCER_LOGS": "producer-logs", "GATEWAY_LOGS": "gateway-logs", "GATEWAY_EVENTS": "gateway-events",
               "OPENWAF_RSYSLOG_IMAGE": "openwaf/rsyslog@sha256:" + "b" * 64,
               "OPENWAF_PROMETHEUS_IMAGE": "openwaf/prometheus@sha256:" + "c" * 64,
               "OPENWAF_GRAFANA_IMAGE": "openwaf/grafana@sha256:" + "d" * 64,
               "COLLECTOR_HOST": "c", "COLLECTOR_PORT": "1", "COLLECTOR_NAME": "c", "QUEUE_MESSAGES": "1",
               "QUEUE_BYTES": "1m", "EXPECTED_SOURCES": "identity", "SOURCE_STALE_SECONDS": "1",
               "VERIFICATION_STALE_SECONDS": "1", "AUTH_FAILURE_THRESHOLD": "1", "GRAFANA_OIDC_ENABLED": "false",
               "OIDC_ISSUER": "https://identity.example.test", "ALERT_WEBHOOK_URL": "http://a.example.test/x",
               "ALERT_OWNER": "owner"}
        rendered = json.loads(rig.run("docker", "compose", "-f", str(rig.DEPLOY / "compose.yaml"), "config",
                                      "--format", "json", env={**os.environ, **env}).stdout)
        self.assertEqual(compose_policy.check(rendered, set()), [])
        reader = rendered["services"]["adapter-identity"]
        self.assertEqual(reader.get("network_mode"), "none")
        self.assertNotIn("networks", reader)
        self.assertNotIn("ports", reader)
        self.assertTrue(reader["read_only"])
        mounts = {v["target"]: v for v in reader["volumes"]}
        self.assertTrue(mounts["/var/lib/identity"].get("read_only", False))
        self.assertTrue(mounts["/etc/openwaf/identity-configuration.yml"].get("read_only", False))
        self.assertFalse(mounts["/var/lib/openwaf-adapter"].get("read_only", False))
        for name, service in rendered["services"].items():
            for volume in service.get("volumes", []):
                if volume.get("source") == "identity-state":
                    self.assertTrue(volume.get("read_only"), f"{name} mounts the sign-in store writable")


class Running(unittest.TestCase):
    """The reader as it runs: its container, mounts and network, on the real identity service."""

    def test_the_running_reader_is_offline_read_only_and_cannot_write(self):
        stack = rig.Rig("openwaf-004-guard", sources="identity")
        self.addCleanup(stack.stop)
        stack.add_identity(secrets.token_urlsafe(24))
        stack.start("identity", "adapter-identity")
        rig.wait_for(lambda: stack.exec("identity", "wget", "-q", "-O", "/dev/null",
                                        "http://127.0.0.1:9091/auth/api/health", check=False).returncode == 0,
                     what="identity service")
        container = stack.compose("ps", "-q", "adapter-identity").stdout.strip()
        inspect = json.loads(rig.run("docker", "inspect", container).stdout)[0]
        self.assertEqual(inspect["HostConfig"]["NetworkMode"], "none")
        self.assertTrue(inspect["HostConfig"]["ReadonlyRootfs"])
        mounts = {m["Destination"]: m for m in inspect["Mounts"]}
        self.assertFalse(mounts["/var/lib/identity"]["RW"], "the sign-in store is mounted writable")
        probe = ("import socket,sys\n"
                 "try:\n"
                 " open('/var/lib/identity/db.sqlite3','ab').close(); sys.exit(10)\n"
                 "except OSError: pass\n"
                 "try:\n"
                 " open('/var/lib/identity/guard-test','w').close(); sys.exit(11)\n"
                 "except OSError: pass\n"
                 "try:\n"
                 " socket.create_connection(('9.9.9.9', 53), timeout=3); sys.exit(12)\n"
                 "except OSError: sys.exit(0)\n")
        answer = stack.exec("adapter-identity", "python3", "-I", "-c", probe, check=False)
        self.assertEqual(answer.returncode, 0, f"write or outbound connection succeeded: {answer.stderr}")


if __name__ == "__main__":
    unittest.main()
