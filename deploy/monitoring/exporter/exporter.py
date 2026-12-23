"""Read-only Prometheus exporter for delivery, source and verification state.

rsyslog statistics and observer results have no scrape endpoint of their own.
Labels are bounded: sources come from EXPECTED_SOURCES, kinds and results from
the event contract. No actor, target or identifier is ever a label.
"""
import json
import os
import socket
import ssl
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

LOGS = Path("/var/lib/openwaf-logs")
VERIFICATION = Path("/var/lib/openwaf-verification")
THRESHOLDS = ("SOURCE_STALE_SECONDS", "VERIFICATION_STALE_SECONDS", "AUTH_FAILURE_THRESHOLD")
KINDS = ("decision", "authentication", "privilege", "process", "execution", "configuration",
         "release", "delivery")
RESULTS = ("allowed", "denied", "failed", "succeeded")
PROGRESS = {"size": 0, "time": 0.0}


def lines(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace").splitlines()
    except FileNotFoundError:
        return []


def statistics():
    latest = {}
    for line in lines(LOGS / "stats.json")[-200:]:
        try:
            item = json.loads(line[line.index("{"):])
        except ValueError:
            continue
        latest[(item.get("origin"), item.get("name"))] = item
    return latest


def epoch(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()


def reachable(tls=Path("/etc/openwaf/tls")):
    """A verified TLS handshake with the collector. The forwarder hands a few
    records to a dead connection before its queue grows, so the queue alone
    cannot show an outage at low volume. This says nothing about retention."""
    try:
        context = ssl.create_default_context(cafile=str(tls / "ca.crt"))
        context.load_cert_chain(tls / "client.crt", tls / "client.key")
        address = (os.environ["COLLECTOR_HOST"], int(os.environ["COLLECTOR_PORT"]))
        with socket.create_connection(address, timeout=3) as raw:
            with context.wrap_socket(raw, server_hostname=os.environ["COLLECTOR_NAME"]):
                return 1
    except (OSError, ssl.SSLError):
        return 0


def metrics(expected):
    # Site thresholds are published so that alert rules need no templating.
    out = [f"openwaf_config_{name.lower()} {float(os.environ[name])}" for name in THRESHOLDS]
    out.append(f"openwaf_collector_reachable {reachable()}")
    stats = statistics()
    # The disk-assisted part of the queue keeps its own size and discard counters.
    queues = [stats[key] for key in (("core.queue", "forward queue"), ("core.queue", "forward queue[DA]"))
              if key in stats]
    if queues:
        size = sum(q["size"] for q in queues)
        # "Progress" is an empty or shrinking queue. It is not proof of retention;
        # only reconciliation with the collector's receipts shows that.
        if size == 0 or size < PROGRESS["size"]:
            PROGRESS["time"] = (LOGS / "stats.json").stat().st_mtime
        PROGRESS["size"] = size
        out += [f"openwaf_queue_messages {size}",
                f"openwaf_queue_discarded_total {sum(q['discarded.full'] + q['discarded.nf'] for q in queues)}",
                f"openwaf_forward_last_progress_timestamp_seconds {PROGRESS['time']}"]
    try:
        out.append(f"openwaf_stats_timestamp_seconds {(LOGS / 'stats.json').stat().st_mtime}")
    except FileNotFoundError:
        out.append("openwaf_stats_timestamp_seconds 0")

    seen = {source: 0.0 for source in expected}
    counts = {(kind, result): 0 for kind in KINDS for result in RESULTS}
    for line in lines(LOGS / "accepted.jsonl"):
        try:
            record = json.loads(line)
            counts[(record["kind"], record["result"])] += 1
            if record["source"] in seen:
                seen[record["source"]] = max(seen[record["source"]], epoch(record["time"]))
        except (ValueError, KeyError):
            continue
    out += [f'openwaf_source_last_event_timestamp_seconds{{source="{s}"}} {t}' for s, t in seen.items()]
    out += [f'openwaf_events_total{{kind="{k}",result="{r}"}} {n}' for (k, r), n in counts.items()]
    out.append(f"openwaf_records_rejected_total {len(lines(LOGS / 'rejected.log'))}")

    # Independent enforcement observations only; service health never sets this.
    passed = 0.0
    for path in VERIFICATION.glob("*.json"):
        try:
            if json.loads(path.read_text())["verdict"] == "Passed":
                passed = max(passed, path.stat().st_mtime)
        except (ValueError, KeyError, OSError):
            continue
    out.append(f"openwaf_verification_last_passed_timestamp_seconds {passed}")
    return "\n".join(out) + "\n"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/metrics":
            self.send_error(404)
            return
        body = metrics(os.environ["EXPECTED_SOURCES"].split(",")).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    for name in ("EXPECTED_SOURCES", "COLLECTOR_HOST", "COLLECTOR_PORT", "COLLECTOR_NAME") + THRESHOLDS:
        if not os.environ.get(name):
            raise SystemExit(f"{name} is not set")
    ThreadingHTTPServer(("0.0.0.0", 9514), Handler).serve_forever()
