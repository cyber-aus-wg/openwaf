"""US1: identity sign-in records become allow-listed events (FR-004-01, -02; LOG-10)."""
import hashlib
import json
import os
import secrets
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools"), str(ROOT / "deploy/monitoring/adapter")]
import contracts  # noqa: E402
import identity  # noqa: E402
import rig  # noqa: E402

CANARY = "SECRETCANARY"


def valid(events):
    records = [{k: v for k, v in e.items() if k not in ("schemaVersion", "receivedAt")} for e in events]
    return contracts.check("event", {"schemaVersion": "1.0.0", "events": records}, {})


def database(path, name):
    source = json.loads((HERE / "fixtures" / name).read_text())
    with sqlite3.connect(path) as db:
        columns = ",".join(source["columns"])
        db.execute(f"CREATE TABLE IF NOT EXISTS authentication_logs ({columns})")
        db.executemany(f"INSERT INTO authentication_logs VALUES ({','.join('?' * len(source['columns']))})",
                       source["rows"])
    db.close()


class Rows(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Path(folder.name, "db.sqlite3")
        self.out = Path(folder.name, "out")
        self.out.mkdir()
        self.config = Path(folder.name, "configuration.yml")
        self.config.write_text("synthetic\n")

    def step(self):
        return identity.Adapter(self.db, self.config, self.out).step()  # a new process each time

    def events(self):
        path = self.out / "identity.log"
        return [json.loads(l) for l in path.read_text().splitlines()] if path.exists() else []

    def test_current_records_name_actor_outcome_and_reason(self):
        database(self.db, "valid/identity-rows.json")
        self.assertTrue(self.step())
        events = self.events()
        self.assertEqual([(e["actor"], e["action"], e["result"], e["reason"]) for e in events], [
            ("user-admin-a", "sign-in-1fa", "succeeded", "accepted"),
            ("user-admin-a", "sign-in-webauthn", "failed", "refused"),
            ("user-admin-a", "sign-in-1fa", "failed", "banned"),
            ("client-192.0.2.7", "sign-in-1fa", "failed", "refused"),
            ("user-" + hashlib.sha256(b"Admin@Example.test").hexdigest()[:16], "sign-in-1fa", "failed", "refused")])
        self.assertEqual(events[2]["time"], "2026-12-22T00:00:03Z")
        revision = "identity-" + hashlib.sha256(b"synthetic\n").hexdigest()[:16]
        for event in events:
            self.assertEqual((event["kind"], event["source"], event["activeRevision"]),
                             ("authentication", "identity", revision))
        self.assertEqual(valid(events), [])
        self.assertNotIn(CANARY, json.dumps(events))

    def test_each_record_is_emitted_once_across_restarts(self):
        database(self.db, "valid/identity-rows.json")
        self.step()
        self.step()
        self.assertEqual(len({e["eventId"] for e in self.events()}), 5)
        self.assertEqual(len(self.events()), 5)

    def test_a_replaced_database_is_read_again(self):
        database(self.db, "valid/identity-rows.json")
        self.step()
        self.db.unlink()
        with sqlite3.connect(self.db) as db:
            columns = "id,time,successful,banned,username,auth_type,remote_ip"
            db.execute(f"CREATE TABLE authentication_logs ({columns})")
            db.execute("INSERT INTO authentication_logs VALUES (1,'2026-12-23 00:00:00+00:00',1,0,'admin-b','1FA','')")
        db.close()
        self.step()
        self.assertEqual(self.events()[-1]["actor"], "user-admin-b")

    def test_an_incompatible_or_absent_database_produces_no_events(self):
        self.assertFalse(self.step())
        self.assertFalse(self.db.exists(), "the reader must not create the producer's database")
        database(self.db, "invalid/identity-rows.json")
        self.assertFalse(self.step())
        self.assertEqual(self.events(), [])


def diagnostics(stack):
    """Where the records stopped: the producer's table, the adapter, or delivery."""
    rows = stack.exec("adapter-identity", "python3", "-I", "-c",
                      "import sqlite3;d=sqlite3.connect('file:/var/lib/identity/db.sqlite3?mode=ro',uri=True);"
                      "print(d.execute('select id,time,successful,banned from authentication_logs').fetchall())",
                      check=False)
    emitted = stack.exec("adapter-identity", "sh", "-c", "cat /var/lib/openwaf-adapter/identity.log", check=False)
    return (f"identity receipts: {len(stack.received())} of 7\ntable: {rows.stdout}{rows.stderr}\n"
            f"adapter output:\n{emitted.stdout}\n"
            + stack.compose("logs", "--no-color", "--tail", "30", "identity", "adapter-identity",
                            check=False).stdout)


class RealIdentity(unittest.TestCase):
    """The shipped identity image and configuration, this fragment's adapter and forwarder."""

    def test_real_sign_ins_reach_the_collector_without_secrets(self):
        stack = rig.Rig("openwaf-004-test", sources="identity")
        self.addCleanup(stack.stop)
        stack.add_identity(secrets.token_urlsafe(24))
        # The forwarder last, while the adapter has written nothing: mounting an empty
        # volume must not take its ownership away from the adapter.
        stack.start("identity", "adapter-identity")
        stack.start("logging", "collector")
        rig.wait_for(lambda: stack.exec("identity", "wget", "-q", "-O", "/dev/null",
                                        "http://127.0.0.1:9091/auth/api/health", check=False).returncode == 0,
                     what="identity service")
        stack.sign_in("admin-a", stack.password)
        stack.sign_in("admin-a", CANARY + "-password")
        stack.sign_in(CANARY.lower() + "-nobody", CANARY)
        for _ in range(4):
            stack.sign_in("admin-a", CANARY + "-again")
        try:
            rig.wait_for(lambda: len(stack.received()) >= 7, seconds=60, what="identity receipts")
        except AssertionError:
            self.fail(diagnostics(stack))
        events = stack.received()
        self.assertEqual(len(events), 7)
        self.assertEqual(len({e["eventId"] for e in events}), 7)
        outcomes = {(e["actor"], e["result"], e["reason"]) for e in events}
        self.assertEqual(outcomes, {("user-admin-a", "succeeded", "accepted"),
                                    ("user-admin-a", "failed", "refused"),
                                    ("user-admin-a", "failed", "banned"),
                                    ("client-192.0.2.7", "failed", "refused")})
        self.assertEqual(valid(events), [])
        exported = json.dumps(events) + stack.record_file("accepted.jsonl") + stack.record_file("rejected.log")
        self.assertNotIn(CANARY.lower(), exported.lower())
        self.assertNotIn(stack.password, exported)


if __name__ == "__main__":
    unittest.main()
