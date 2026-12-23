#!/usr/bin/env python3
"""Turn the identity service's sign-in records into events (FR-004-01, FR-004-02; LOG-10).

    identity.py DATABASE CONFIGURATION OUTPUT_DIR [--follow SECONDS]

Reads Authelia's authentication_logs table read-only: its log file at the shipped
level records refusals but no successful sign-in. Only the named columns are
selected. A username that is not a plain lower-case name is replaced by a digest
(people type passwords into that field). activeRevision is the digest of the
configuration file on disk, which does not prove the service has loaded it.
"""
import hashlib
import ipaddress
import json
import os
import re
import sqlite3
import sys
import time
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

NAME = re.compile(r"[a-z0-9][a-z0-9._-]{0,58}")
QUERY = ("SELECT id, time, successful, banned, username, auth_type, remote_ip FROM authentication_logs "
         "WHERE id >= ? ORDER BY id LIMIT 500")


def digest(data):
    return hashlib.sha256(data).hexdigest()[:16]


def actor(username, address):
    if username:
        return f"user-{username if NAME.fullmatch(username) else digest(username.encode())}"
    try:
        return "client-" + str(ipaddress.ip_address(address)).replace(":", "-").split("%")[0]
    except ValueError:
        return "unknown"


def convert(row, revision):
    """One table row; None if unusable."""
    number, moment, successful, banned, username, method, address = row
    try:
        moment = datetime.fromisoformat(moment).astimezone(timezone.utc)
        method = method.lower()
        number = int(number)
    except (AttributeError, TypeError, ValueError):
        return None
    if not NAME.fullmatch(method):
        return None
    ident = f"id-{number}-{digest(str(row[1]).encode())}"
    return {"schemaVersion": "1.0.0", "eventId": ident, "correlationId": ident,
            "time": moment.strftime("%Y-%m-%dT%H:%M:%SZ"), "source": "identity", "kind": "authentication",
            "actor": actor(username, address), "target": "management", "action": f"sign-in-{method}",
            "result": "succeeded" if successful and not banned else "failed",
            "activeRevision": revision, "asset": "identity",
            "reason": "banned" if banned else "accepted" if successful else "refused"}


class Adapter:
    def __init__(self, database, configuration, output_dir, output_limit=8 << 20):
        self.database, self.configuration = Path(database), Path(configuration)
        self.output, self.output_limit = Path(output_dir), output_limit

    def _state(self):
        try:
            return json.loads((self.output / "identity.state").read_text())
        except (FileNotFoundError, ValueError):
            return {"id": 0, "time": None}

    def step(self):
        """Emit rows not yet seen. False if the records cannot be read."""
        state = self._state()
        try:
            revision = f"identity-{digest(self.configuration.read_bytes())}"
            # mode=ro never creates or writes the producer's database.
            with closing(sqlite3.connect(f"{self.database.resolve().as_uri()}?mode=ro", uri=True,
                                         timeout=2)) as db:
                rows = db.execute(QUERY, (state["id"],)).fetchall()
        except (OSError, sqlite3.Error) as error:
            print(f"openwaf-identity-adapter: cannot read records: {type(error).__name__}: {error}",
                  file=sys.stderr, flush=True)
            return False
        if rows and rows[0][0] == state["id"] and rows[0][1] == state["time"]:
            rows = rows[1:]
        elif state["id"]:
            # The row we stopped at is gone or differs: the database was replaced or
            # restored. Read it again; unchanged records keep their event IDs.
            self._save({"id": 0, "time": None})
            return self.step()
        events = [e for e in (convert(row, revision) for row in rows) if e]
        if len(events) != len(rows):
            print(f"openwaf-identity-adapter: {len(rows) - len(events)} unusable records skipped",
                  file=sys.stderr, flush=True)
        if events:
            path = self.output / "identity.log"
            if path.exists() and path.stat().st_size > self.output_limit:
                os.truncate(path, 0)
            with open(path, "a", encoding="utf-8") as handle:
                handle.write("".join(json.dumps(e, separators=(",", ":")) + "\n" for e in events))
        if rows:
            self._save({"id": rows[-1][0], "time": rows[-1][1]})
        return True

    def _save(self, state):
        temporary = self.output / "identity.state.tmp"
        temporary.write_text(json.dumps(state))
        os.replace(temporary, self.output / "identity.state")


def main(argv):
    os.umask(0o022)  # the forwarder reads the events as a different user
    adapter = Adapter(*argv[:3])
    while True:
        readable = adapter.step()
        if len(argv) < 5:
            return 0 if readable else 2
        time.sleep(float(argv[4]))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
