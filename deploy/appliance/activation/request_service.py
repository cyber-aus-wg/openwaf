#!/usr/bin/env python3
"""Accept site activation requests written by the setup API (FR-001-09).

    VOLUME/requests/<operationId>.json   written by the setup API
    VOLUME/candidates/<sha256>.json      the site document a request names
    VOLUME/results/<operationId>.json    written by this service only
    VOLUME/results/status.json           what may be asked for; written at every run

Everything on the volume is untrusted. A request is activated at most once. The
host journals its intent before any change and, after an interruption, reports
what is running instead of repeating the activation. Runs on the host.

    request_service.py --volume DIR --state DIR --appliance-state DIR \\
        --gateway-state DIR --bundle DIR... --secrets DIR --public-key sign.pub \\
        --readiness "command" [--compose -p openwaf ...]

Handles what is waiting, publishes the status, then exits: 0 handled, 2 could not run.

The activator supplies exclusive(), active(), origins(), site(), trust_references(),
policies(), activate(document) returning (state, reasons) and reconcile(expected, candidate) returning "applied",
"unchanged" or "isolated".
"""
import argparse
import contextlib
import fcntl
import hashlib
import json
import os
import re
import shlex
import shutil
import stat
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
import contracts  # noqa: E402

REQUEST_NAME = re.compile(r"([a-z0-9][a-z0-9-]{7,63})\.json")
REQUEST_LIMIT, CANDIDATE_LIMIT = 4096, 256 * 1024
NOFOLLOW = os.O_NOFOLLOW | os.O_CLOEXEC
SETUP_GID = 8060  # the reserved setup API identity (compose_policy.SETUP_UID)


class Refused(Exception):
    pass


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key")
    return result


def parse(data):
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=unique)
    except (ValueError, RecursionError):
        return None


def read(folder, name, limit):
    """Bytes of a small regular file, or None. Links and pipes are not followed or waited on."""
    try:
        handle = os.open(name, os.O_RDONLY | os.O_NONBLOCK | NOFOLLOW, dir_fd=folder)
    except OSError:
        return None
    try:
        if not stat.S_ISREG(os.fstat(handle).st_mode):
            return None
        with os.fdopen(handle, "rb", closefd=False) as stream:
            data = stream.read(limit + 1)
        return data if len(data) <= limit else None
    finally:
        os.close(handle)


def consume(folder, name):
    """Remove an entry, whatever it is, without following links."""
    try:
        os.unlink(name, dir_fd=folder)
    except FileNotFoundError:
        pass
    except IsADirectoryError:
        shutil.rmtree(name, dir_fd=folder)


def replace(path, document):
    temporary = path.with_suffix(".tmp")
    with open(temporary, "w", encoding="utf-8") as handle:
        json.dump(document, handle)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def codes(reasons):
    """Stable codes only: validator detail after the colon stays on the host."""
    found = {str(r).split(":", 1)[0] for r in reasons}
    return sorted(c if re.fullmatch(r"[A-Z][A-Z_]{1,47}", c) else "ACTIVATION_FAILED" for c in found)[:16]


class Service:
    def __init__(self, volume, state, activator, reader_group=None):
        self.volume, self.activator = Path(volume), activator
        self.reader_group = reader_group  # the status names the sites: only this group reads it
        self.state = Path(state)
        self.journal = self.state / "journal"

    @contextlib.contextmanager
    def _folders(self):
        """Hold the lock and the three volume folders, none reached through a link."""
        self.journal.mkdir(parents=True, exist_ok=True)
        opened = []
        try:
            with open(self.state / "requests.lock", "w") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                for name in ("requests", "candidates", "results"):
                    opened.append(os.open(self.volume / name, os.O_RDONLY | os.O_DIRECTORY | NOFOLLOW))
                yield opened
        finally:
            for handle in opened:
                os.close(handle)

    def run_once(self):
        """Finish interrupted operations, then handle every waiting request."""
        with self._folders() as (requests, candidates, results):
            outcomes = []
            for entry in sorted(self.journal.glob("*.json")):
                record = json.loads(entry.read_text())
                if record["result"] is None:
                    with self.activator.exclusive():
                        outcomes.append(self._recover(entry, record, results))
            for name in sorted(os.listdir(requests)):
                match = REQUEST_NAME.fullmatch(name)
                if match:
                    with self.activator.exclusive():
                        outcomes.append(self._handle(match[1], name, requests, candidates, results))
                if name.endswith(".json") and not name.startswith("."):
                    consume(requests, name)  # anything left would start the unit again
            with self.activator.exclusive():
                self._publish(results, "status.json", self._status(), self.reader_group)
            return outcomes

    def _status(self):
        status = {"schemaVersion": "1.0.0", "recordedAt": now(), "activeRevision": self.activator.active(),
                  "activeSite": self.activator.site(),
                  "origins": [{"address": a, "port": p} for a, p in sorted(self.activator.origins())],
                  "trustReferences": self.activator.trust_references(), "policies": self.activator.policies()}
        if contracts.check("activation-status", status, {}):
            raise ValueError("the status does not meet its contract")
        return status

    def _handle(self, operation, name, requests, candidates, results):
        data = read(requests, name, REQUEST_LIMIT)
        if data is None:
            return {"operationId": operation, "state": "refused", "codes": ["REQUEST_UNREADABLE"]}
        request = parse(data)
        if contracts.check("activation-request", request, {}):
            # Without a valid request there is no digest to report against.
            return {"operationId": operation, "state": "refused", "codes": ["REQUEST_INVALID"]}
        entry = self.journal / f"{operation}.json"
        if entry.exists():
            record = json.loads(entry.read_text())
            if record["request"] != request:
                return {"operationId": operation, "state": "refused", "codes": ["OPERATION_CONFLICT"]}
            self._publish(results, f"{operation}.json", record["result"])
            return record["result"]
        if request["operationId"] != operation:
            return self._finish(entry, {**request, "operationId": operation},
                                "refused", ["OPERATION_MISMATCH"], results)
        try:
            document = self._candidate(request, candidates)
        except Refused as refused:
            return self._finish(entry, request, "refused", [str(refused)], results)
        replace(entry, {"request": request, "candidateRevision": document["revision"], "result": None})
        try:
            state, reasons = self.activator.activate(document)
        except Exception as error:  # any failure: look at what is running, never retry
            print(f"activation failed: {type(error).__name__}: {error}", file=sys.stderr)
            return self._recover(entry, json.loads(entry.read_text()), results, "ACTIVATION_FAILED")
        for reason in reasons:
            print(f"{operation}: {reason}", file=sys.stderr)
        return self._finish(entry, request, state, codes(reasons), results)

    def _candidate(self, request, candidates):
        expected = request["expectedActiveRevision"]
        if expected != self.activator.active():
            raise Refused("STALE_REVISION")
        digest = request["draftDigest"].removeprefix("sha256:")
        data = read(candidates, f"{digest}.json", CANDIDATE_LIMIT)
        if data is None:
            raise Refused("CANDIDATE_UNREADABLE")
        if hashlib.sha256(data).hexdigest() != digest:
            raise Refused("DIGEST_MISMATCH")
        document = parse(data)
        if contracts.check("site", document, {}):
            raise Refused("CANDIDATE_INVALID")
        if document["expectedActiveRevision"] != expected or document["revision"] == expected:
            raise Refused("REVISION_MISMATCH")
        approved = self.activator.origins()
        if any((s["origin"]["address"], s["origin"]["port"]) not in approved for s in document["sites"]):
            raise Refused("ORIGIN_NOT_APPROVED")
        return document

    def _recover(self, entry, record, results, failure="INTERRUPTED"):
        request = record["request"]
        found = self.activator.reconcile(request["expectedActiveRevision"], record["candidateRevision"])
        state, reasons = {"applied": ("applied", []), "unchanged": ("refused", [failure]),
                          "isolated": ("isolated", [failure])}.get(found, ("indeterminate", [failure]))
        return self._finish(entry, request, state, reasons, results)

    def _finish(self, entry, request, state, reasons, results):
        result = {"schemaVersion": "1.0.0", "operationId": request["operationId"],
                  "draftDigest": request["draftDigest"],
                  "expectedActiveRevision": request["expectedActiveRevision"],
                  "activeRevision": self.activator.active(), "state": state, "codes": reasons,
                  "recordedAt": now()}
        previous = json.loads(entry.read_text()) if entry.exists() else {}
        replace(entry, {"request": previous.get("request", request),
                        "candidateRevision": previous.get("candidateRevision"), "result": result})
        self._publish(results, f"{request['operationId']}.json", result)
        return result

    def _publish(self, results, name, document, group=None):
        temporary = f".{uuid.uuid4().hex}"
        handle = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | NOFOLLOW, 0o644, dir_fd=results)
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            if group is not None:
                os.fchown(stream.fileno(), -1, group)
            os.fchmod(stream.fileno(), 0o644 if group is None else 0o640)  # whatever the umask
            json.dump(document, stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, name, src_dir_fd=results, dst_dir_fd=results)


def main(argv=None):
    import activate
    import appliance_activator

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for name in ("volume", "state", "appliance-state", "gateway-state", "secrets", "public-key", "readiness"):
        parser.add_argument(f"--{name}", required=True)
    parser.add_argument("--bundle", action="append", required=True)
    parser.add_argument("--inventory", default="/srv/openwaf/inventory",
                        help="folder holding live.json and recovery.json, read at each admission")
    parser.add_argument("--support", default=str(Path(__file__).resolve().parents[3] / "policies/support.json"))
    parser.add_argument("--compose", nargs=argparse.REMAINDER, default=[])
    args = parser.parse_args(argv)
    # Without the snapshot an admission removes any older one, and rollback to it is refused.
    take, judge = activate.inventory_snapshot(Path(args.inventory), Path(args.support))
    control = activate.Controller(args.appliance_state, activate.LinuxHost(shlex.split(args.readiness)),
                                  snapshot=take, judge=judge)
    activator = appliance_activator.ApplianceActivator(
        control, args.gateway_state, Path(args.state) / "work", args.bundle, args.secrets, args.public_key,
        compose=args.compose)
    try:
        outcomes = Service(args.volume, args.state, activator, reader_group=SETUP_GID).run_once()
    except (OSError, ValueError, KeyError) as error:
        print(f"could not run: {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(outcomes, indent=2))
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))  # python -I omits the script folder
    sys.exit(main())
