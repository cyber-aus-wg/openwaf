"""US1: the gateway's dispatch and audit output becomes allow-listed events (FR-004-01, -02)."""
import importlib.util
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "deploy/monitoring/adapter")]
import adapter  # noqa: E402
import contracts  # noqa: E402


def load(name, path):
    """Both features call their harness rig.py."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


monitoring = load("monitoring_rig", HERE / "rig.py")
rig = load("protection_rig", ROOT / "tests/protection/rig/rig.py")

CANARY = "SECRETCANARY"
DIGEST = "sha256:" + "a" * 64


def dispatch(ident="1", **changes):
    return {"event": "dispatch", "request_id": ident * 32, "time": "2026-12-22T10:00:01+10:00",
            "site": "site-a", "client": "192.0.2.7", "method": "POST", "status": 200,
            "upstream": "172.18.0.3:8443", "revision": "revision-a", "policy": DIGEST,
            "mode": "enforce", "uri": f"/{CANARY}", "cookie": CANARY, **changes}


def audit(ident="1", *rules):
    return {"transaction": {"unique_id": ident * 32, "client_ip": "192.0.2.7",
                            "request": {"uri": f"/?token={CANARY}", "headers": {"Cookie": CANARY}},
                            "messages": [{"message": CANARY, "details": {"ruleId": str(r), "data": CANARY}}
                                         for r in rules]}}


def convert(record, *rules):
    return adapter.convert(record, list(rules))


def valid(event):
    record = {k: v for k, v in event.items() if k != "schemaVersion"}  # per line for producers only
    return contracts.check("event", {"schemaVersion": "1.0.0", "events": [record]}, {})


class Conversion(unittest.TestCase):
    def test_allowed_request_names_no_rule(self):
        event = convert(dispatch())
        self.assertEqual((event["kind"], event["result"], event["dispatch"]),
                         ("decision", "allowed", "dispatched"))
        self.assertNotIn("ruleId", event)
        self.assertEqual((event["time"], event["actor"], event["action"]),
                         ("2026-12-22T00:00:01Z", "client-192.0.2.7", "post"))
        self.assertEqual(valid(event), [])

    def test_denial_records_the_deciding_rule_not_the_score_summary(self):
        event = convert(dispatch(status=403, upstream=""), 949110, 942100)
        self.assertEqual((event["result"], event["dispatch"], event["ruleId"]),
                         ("denied", "not-dispatched", 942100))
        self.assertEqual(valid(event), [])

    def test_denial_without_a_rule_states_why(self):
        event = convert(dispatch(status=413, upstream=""))
        self.assertEqual((event["result"], event["reason"]), ("denied", "http-413"))
        self.assertNotIn("ruleId", event)
        self.assertEqual(valid(event), [])

    def test_outage_is_a_failed_delivery_and_never_a_block(self):
        for upstream in ("", "172.18.0.3:8443"):
            event = convert(dispatch(status=502, upstream=upstream))
            self.assertEqual((event["kind"], event["result"], event["dispatch"]),
                             ("delivery", "failed", "unknown"))
            self.assertEqual(valid(event), [])

    def test_origin_refusal_is_not_a_gateway_denial(self):
        self.assertEqual(convert(dispatch(status=403))["result"], "allowed")

    def test_detection_mode_keeps_the_rule_on_an_allowed_request(self):
        event = convert(dispatch(mode="detect"), 942100, 949110)
        self.assertEqual((event["result"], event["ruleId"]), ("allowed", 942100))

    def test_ipv6_client_and_unusual_method_stay_within_the_contract(self):
        event = convert(dispatch(client="2001:db8::1", method=f"X{CANARY}"))
        self.assertEqual((event["actor"], event["action"]), ("client-2001-db8--1", "other"))
        self.assertNotIn(CANARY, json.dumps(event))

    def test_unusable_records_are_skipped_not_guessed(self):
        for change in ({"site": ""}, {"request_id": CANARY}, {"policy": ""}, {"revision": CANARY},
                       {"time": "yesterday"}, {"status": CANARY}):
            self.assertIsNone(convert(dispatch(**change)), change)


class Files(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.input, self.output = Path(folder.name, "in"), Path(folder.name, "out")
        self.input.mkdir()
        self.output.mkdir()

    def add(self, name, *records, end="\n"):
        with (self.input / name).open("a") as handle:
            handle.write("\n".join(json.dumps(r) for r in records) + end)

    def events(self):
        path = self.output / "gateway.log"
        return [json.loads(l) for l in path.read_text().splitlines()] if path.exists() else []

    def step(self, limit=1 << 20):
        adapter.Adapter(self.input, self.output, limit).step()  # a new process each time

    def test_waits_for_the_audit_record_then_emits_once(self):
        self.add("dispatch.log", dispatch(status=403, upstream=""))
        self.step()
        self.assertEqual(self.events(), [])
        self.add("audit.log", audit("1", 100001))
        self.step()
        self.step()
        self.assertEqual([(e["eventId"], e["ruleId"]) for e in self.events()], [("gw-" + "1" * 32, 100001)])
        self.assertNotIn(CANARY, (self.output / "gateway.log").read_text())
        self.assertNotIn(CANARY, (self.output / "adapter.state").read_text())

    def test_partial_and_broken_lines_are_not_converted(self):
        self.add("dispatch.log", dispatch(), end='\n{"event":"disp')
        with (self.input / "audit.log").open("a") as handle:
            handle.write("not json\n")
        self.step()
        self.step()
        self.assertEqual(len(self.events()), 1)

    def test_consumed_files_are_emptied_once_large(self):
        self.add("dispatch.log", dispatch("2"))
        self.add("audit.log", audit("2"))
        for _ in range(3):
            self.step(limit=10)
        self.assertEqual([(self.input / n).stat().st_size for n in ("dispatch.log", "audit.log")], [0, 0])
        self.add("dispatch.log", dispatch("3"))
        self.step()
        self.step()
        self.assertEqual(len(self.events()), 2)


class Delivery(unittest.TestCase):
    """The shipped adapter and forwarder services, with a synthetic collector."""

    def test_gateway_lines_reach_the_collector_without_secrets(self):
        stack = monitoring.Rig("openwaf-004-adapter")
        self.addCleanup(stack.stop)
        stack.start("logging", "adapter", "collector")
        for name, record in (("audit.log", audit("4", 100001)), ("dispatch.log", dispatch("4", status=403, upstream="")),
                             ("dispatch.log", dispatch("5"))):
            path = stack.dir / "gateway-logs" / name
            with path.open("a") as handle:
                handle.write(json.dumps(record) + "\n")
            path.chmod(0o666)
        monitoring.wait_for(lambda: len(stack.received()) >= 2, what="gateway receipts")
        records = {r["eventId"][3]: r for r in stack.received()}
        self.assertEqual((records["4"]["ruleId"], records["5"]["result"]), (100001, "allowed"))
        self.assertNotIn(CANARY, json.dumps(stack.received()) + stack.record_file("rejected.log"))


class RealGateway(unittest.TestCase):
    """The real gateway fragment and adapter sharing the volumes the fragments declare."""

    def test_real_dispatch_and_audit_output_is_converted(self):
        stack = rig.Rig("adapter")
        stack.env.update({name: "unused" for name in (
            "COLLECTOR_HOST", "COLLECTOR_PORT", "COLLECTOR_NAME", "QUEUE_MESSAGES", "QUEUE_BYTES",
            "EXPECTED_SOURCES", "SOURCE_STALE_SECONDS", "VERIFICATION_STALE_SECONDS", "AUTH_FAILURE_THRESHOLD",
            "GRAFANA_OIDC_ENABLED", "OIDC_ISSUER", "ALERT_WEBHOOK_URL", "ALERT_OWNER", "OPENWAF_RSYSLOG_IMAGE",
            "OPENWAF_PROMETHEUS_IMAGE",
            "OPENWAF_GRAFANA_IMAGE")})
        stack.env.update(monitoring.built("exporter"))
        site = stack.dir / "site/monitoring/adapter"
        site.mkdir(parents=True)
        (site / "adapter.py").write_bytes((ROOT / "deploy/monitoring/adapter/adapter.py").read_bytes())
        for path in (stack.dir / "site", site.parent, site):
            path.chmod(0o755)
        (site / "adapter.py").chmod(0o644)
        stack.env["OPENWAF_SITE"] = str(stack.dir / "site")
        stack.files += ["-f", str(ROOT / "deploy/monitoring/compose.yaml")]
        self.addCleanup(stack.stop)
        stack.activate([stack.site("site-a")], [stack.policy()], "revision-a")
        stack.compose("up", "-d", "--quiet-pull", "gateway", "origin-a", "origin-b", "adapter")
        stack.url_port = stack.port("gateway")
        stack.wait_ready()
        allowed = stack.request("/ok")[1]["X-Request-Id"]
        denied = stack.request(f"/?q={CANARY}", headers=rig.MARKER)[1]["X-Request-Id"]

        def read():
            return stack.compose("exec", "-T", "adapter", "sh", "-c",
                                 "cat /var/log/openwaf/gateway-events/gateway.log 2>/dev/null || true").stdout
        for _ in range(30):
            if denied in read() and allowed in read():
                break
            time.sleep(1)
        events = {e["correlationId"]: e for e in map(json.loads, read().splitlines())}
        self.assertEqual((events[allowed]["result"], events[allowed]["dispatch"]), ("allowed", "dispatched"))
        self.assertEqual((events[denied]["result"], events[denied]["dispatch"], events[denied]["ruleId"]),
                         ("denied", "not-dispatched", 100001))
        modes = stack.compose("exec", "-T", "adapter", "stat", "-c", "%a", "/var/log/openwaf/gateway-events",
                              "/var/log/openwaf/gateway-events/gateway.log").stdout.split()
        self.assertEqual(modes, ["755", "644"])  # the forwarder is another user
        for event in (events[allowed], events[denied]):
            self.assertEqual(valid(event), [])
        self.assertNotIn(CANARY, read())


if __name__ == "__main__":
    unittest.main()
