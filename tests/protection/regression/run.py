#!/usr/bin/env python3
"""Shipped-policy regression and baseline workload on a disposable replica (T018).

    run.py --crs coreruleset-4.25.3.tar.gz --out FILE [--seconds 60] [--soak 300]

The archive is https://github.com/coreruleset/coreruleset/archive/refs/tags/v4.25.3.tar.gz
and must match the digest below. Needs Docker, OpenSSL, go-ftw, k6 and PyYAML. No
load, resource or false-positive budget is agreed, so this records a baseline
and gives no PERF, API-04 or WAF-05 verdict. The synthetic marker is not loaded.
"""
import argparse
import calendar
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tarfile
import threading
import time
import urllib.parse
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "rig"))
from rig import Rig, run  # noqa: E402

ARCHIVE = "3c46a1b3199e24346ef75a00b1079751bd2af1ed8d8f3d6177ce30be79906d81"
MARKER_RULE = ('SecRule REQUEST_HEADERS:X-CRS-Test "@unconditionalMatch" '
               '"id:999999,phase:1,pass,log,t:none,msg:\'X-CRS-Test %{MATCHED_VAR}\'"\n')
JSON = {"Content-Type": "application/json"}
RUNNER = "python:3.14-slim@sha256:f184ac0582d6fbb935f7398493e0e2dc0a378afb0ee0ce9fe9cf42529e419f76"


def stamp():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# Reviewed mismatches under the shipped policy. The refusals were replayed on the
# raw socket on 2026-12-23: denied, nothing dispatched. A mismatch that is not
# listed here fails the run.
EXPLAINED = {reason: cases.split() for reason, cases in (
    ("refused 403 by rule 920610, nothing dispatched; the case expects 400", "920100-8 920610-2"),
    ("refused 421 before inspection, the Host names no site; the case expects 400", "920270-4"),
    ("refused 400 by engine rule 200002 before rule 922130, nothing dispatched",
     "922130-1 922130-2 922130-4 922130-7"),
    ("refused 400 by engine rule 200003 before rule 920120, nothing dispatched; replayed 2026-12-24", "920120-41"),
    ("by design: the baseline sets tx.crs_xml_attr_inspect=1, the case assumes the LTS default of 0", "932120-7"),
    ("unsupported: tx.crs_validate_utf8_encoding is off by default", "920250-1 920250-2 920250-3 920250-4"),
    ("unsupported: argument length limits are unset site values", "920370-1 920390-1"),
    ("unsupported: upload size limits are unset site values", "920400-1 920410-1"),
    ("unsupported: upstream documents that the case fails over HTTP/1.1", "920640-4"))}


def seconds_of(text):
    return calendar.timegm(time.strptime(text, "%Y-%m-%dT%H:%M:%SZ"))


def corpus(rig):
    cases = []
    for item in json.loads((HERE / "corpus.json").read_text()):
        body, headers = None, {}
        if "json" in item:
            value = dict(item["json"])
            if "repeat" in value:
                value["description"] *= value.pop("repeat")
            body, headers = json.dumps(value).encode(), JSON
        elif "form" in item:
            body = urllib.parse.urlencode(item["form"]).encode()
            headers = {"Content-Type": "application/x-www-form-urlencoded"}
        status, response, _, case = rig.request(item["path"], method=item["method"], body=body, headers=headers)
        cases.append({"name": item["name"], "status": status, "originReceipts": len(rig.receipts(case)),
                      "rules": rig.rules(response["X-Request-Id"])})
    denied = [c for c in cases if c["status"] != 200 or c["originReceipts"] != 1]
    return {"evaluated": len(cases), "incorrectlyBlocked": len(denied), "cases": cases,
            "criticalWorkflows": "none agreed by an application owner"}


def paranoia(rules):
    """Rule ID to paranoia level, from the CRS sources' own tags."""
    found = {}
    for path in rules.glob("*.conf"):
        for block in re.split(r"\n(?=SecRule|SecAction)", path.read_text()):
            ident = re.search(r"\bid:(\d+)", block)
            level = re.search(r"paranoia-level/(\d)", block)
            if ident and level:
                found[int(ident[1])] = int(level[1])
    return found


def adapt_for_ftw(rig):
    """Replica only. go-ftw reads matches from the error log at info level, and its
    cases and log markers send their own Host, so the first site answers any name.
    Its SNI must still be the site's own."""
    path = (rig.state / "current").resolve() / "nginx.conf"
    text = path.read_text()
    listens = "listen 8443 ssl{0};\n    listen [::]:8443 ssl{0};"
    for old, new in (("error_log /dev/stderr warn;", "error_log /dev/stderr info;"),
                     (listens.format(" default_server"), listens.format("")),
                     (listens.format("") + "\n    server_name a.example.test;",
                      listens.format(" default_server") + "\n    server_name a.example.test;"),
                     ("if ($ssl_server_name != $host)", "if ($ssl_server_name != a.example.test)")):
        assert old in text, old
        text = text.replace(old, new, 1)
    path.write_text(text)
    rig.compose("exec", "-T", "gateway", "nginx", "-c", "/etc/openwaf/current/nginx.conf",
                "-e", "/dev/stderr", "-s", "reload")
    time.sleep(2)


def unsendable(tests):
    """go-ftw 2.8 refuses to build these: a raw CR or LF inside a header."""
    found = []
    for path in tests.rglob("*.yaml"):
        for test in (yaml.safe_load(path.read_text()) or {}).get("tests", []):
            for stage in test["stages"]:
                headers = stage.get("input", stage.get("stage", {}).get("input", {})).get("headers") or {}
                if any(c in f"{k}{v}" for k, v in headers.items() for c in "\r\n"):
                    found.append(f"{path.stem}-{test['test_id']}")
                    break
    return sorted(found)


def describe(tests, failed):
    """What each mismatched case asserts, so the list can be reviewed."""
    found = {}
    for name in failed:
        rule, number = name.split("-")
        path, = tests.rglob(f"{rule}.yaml")
        test, = (t for t in yaml.safe_load(path.read_text())["tests"] if str(t["test_id"]) == number)
        stage = test["stages"][0]
        output = stage.get("output") or stage.get("stage", {}).get("output") or {}
        log = output.get("log") or {}
        expects = ("rule not to match" if log.get("no_expect_ids") else
                   "rule to match" if log.get("expect_ids") else f"status {output.get('status')}")
        found[name] = {"expects": expects, "description": " ".join(str(test.get("desc", "")).split())[:160]}
    return found


def ftw(rig, source):
    """go-ftw against the shipped policy; rules above its paranoia level are not run."""
    tests = source / "tests/regression/tests"
    levels = paranoia(source / "rules")
    every = {}
    for path in tests.rglob("*.yaml"):
        rule = int(path.stem)
        every[rule] = len(re.findall(r"^\s*-\s+test_id:", path.read_text(), re.M))
    skipped = {r: n for r, n in every.items()
               if levels.get(r, 1) > 1 or path_group(r) >= 950}          # response rules: body access is off
    include = "^(%s)-" % "|".join(str(r) for r in sorted(set(every) - set(skipped)))
    refused = [t for t in unsendable(tests) if int(t.split("-")[0]) not in skipped]
    ignored = "  ignore:\n" if refused else ""
    ignored += "".join(f'    "^{t}$": "go-ftw cannot send it"\n' for t in refused)
    adapt_for_ftw(rig)
    log = rig.dir / "waf.log"
    with open(log, "wb") as sink:
        follow = subprocess.Popen(["docker", "compose", *rig.files, "logs", "-f", "--no-log-prefix",
                                   "--since", "1s", "gateway"], stdout=sink, stderr=sink, env=rig.env)
        config = rig.dir / "ftw.yaml"
        config.write_text("""logfile: /run/waf.log
logmarkerheadername: X-CRS-Test
testoverride:
  input:
    dest_addr: a.example.test
    port: 8443
    protocol: https
""" + ignored)
        # Inside the gateway's network, so the site name resolves and is sent as SNI.
        done = subprocess.run(
            ["docker", "run", "--rm", "--network", f"{rig.project}_back", "--user", "65534:65534", "--read-only",
             "--cap-drop", "ALL", "--security-opt", "no-new-privileges:true", "--tmpfs", "/tmp", "-w", "/tmp",
             "-v", f"{shutil.which('go-ftw')}:/usr/local/bin/go-ftw:ro", "-v", f"{source}:/crs:ro",
             "-v", f"{log}:/run/waf.log:ro", "-v", f"{config}:/run/ftw.yaml:ro", "--entrypoint", "go-ftw", RUNNER,
             "--config", "/run/ftw.yaml", "--overrides", "/crs/tests/regression/nginx-overrides.yaml", "run",
             "-d", "/crs/tests/regression/tests", "-i", include, "--skip-tls-verification", "-o", "json",
             "--max-marker-retries", "100", "--max-marker-log-lines", "5000"],
            capture_output=True, text=True, timeout=3600)
        follow.terminate()
        follow.wait()
    try:
        result = json.loads(done.stdout[done.stdout.index("{"):])
    except ValueError:
        raise RuntimeError(done.stdout[-3000:] + done.stderr[-3000:]) from None
    return {"tool": run("go-ftw", "--version").stdout.splitlines()[0], "exit": done.returncode,
            "crs": "4.25.3", "archiveSha256": ARCHIVE, "shippedParanoiaLevel": 1,
            "overrides": "upstream nginx-overrides.yaml; each case sends its own Host",
            "replicaAdaptation": "error_log info; first site answers any Host (SNI still checked); body limit 1 MiB",
            "testsInArchive": sum(every.values()),
            "unsendableByRunner": refused,
            "unsupportedUnderShippedPolicy": {"tests": sum(skipped.values()), "rules": sorted(skipped)},
            "result": result, "mismatches": describe(tests, result.get("failed") or [])}


def path_group(rule):
    return rule // 1000


def stats(rig, stop, samples):
    name = rig.compose("ps", "-q", "gateway").stdout.strip()
    while not stop.wait(2):
        done = run("docker", "stats", "--no-stream", "--format", "{{.CPUPerc}} {{.MemUsage}}", name, check=False)
        if done.returncode == 0 and done.stdout:
            cpu, memory = done.stdout.split()[:2]
            value, unit = re.match(r"([\d.]+)(\w+)", memory).groups()
            samples.append((float(cpu.rstrip("%")),
                            float(value) * {"KiB": 1 / 1024, "MiB": 1, "GiB": 1024}[unit]))


def k6(rig, base, seconds, rate, during=None):
    summary, samples, stop = rig.dir / "k6.json", [], threading.Event()
    sampler = threading.Thread(target=stats, args=(rig, stop, samples))
    sampler.start()
    load = subprocess.Popen(["k6", "run", "-q", "--summary-export", str(summary), "-e", f"BASE={base}",
                             "-e", f"SECONDS={seconds}", "-e", f"RATE={rate}", str(HERE / "compare.js")],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    events = during() if during else []
    load.wait(timeout=seconds + 300)
    stop.set()
    sampler.join()
    metrics = json.loads(summary.read_text())["metrics"]
    duration, checks = metrics["http_req_duration"], metrics["checks"]
    return {"seconds": seconds, "requestedPerSecond": rate,
            "latencyMs": {k: round(duration[k], 2) for k in ("med", "p(95)", "p(99)", "max")},
            "requests": metrics["http_reqs"]["count"], "perSecond": round(metrics["http_reqs"]["rate"], 1),
            "errors": checks["fails"], "dropped": metrics.get("dropped_iterations", {}).get("count", 0),
            "gatewayCpuPercent": {"mean": round(sum(s[0] for s in samples) / len(samples), 1),
                                  "max": max(s[0] for s in samples)},
            "gatewayMemoryMiB": {"first": samples[0][1], "last": samples[-1][1], "max": max(s[1] for s in samples)},
            "events": events}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--crs", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--seconds", type=int, default=60)
    parser.add_argument("--soak", type=int, default=300)
    parser.add_argument("--rate", type=int, default=100)
    a = parser.parse_args()
    for tool in ("go-ftw", "k6"):
        if not shutil.which(tool):
            sys.exit(f"missing tool: {tool}")
    if hashlib.sha256(Path(a.crs).read_bytes()).hexdigest() != ARCHIVE:
        sys.exit("the archive does not match the pinned digest")
    rig = Rig("regression")
    record = {"startedAt": stamp(), "origin": "synthetic", "verdict": "none: budgets not agreed"}
    try:
        with tarfile.open(a.crs) as archive:
            archive.extractall(rig.dir / "crs", filter="data")
        source, = (rig.dir / "crs").iterdir()
        local = rig.dir / "regression"
        (local / "rules").mkdir(parents=True)
        (local / "rules/regression-log-marker.conf").write_text(MARKER_RULE)
        (local / "probes.json").write_text('{"probes": []}')
        sites = [rig.site("site-a", body=1048576), rig.site("site-b")]
        shipped = rig.policy(revision="p-shipped", marker=False)
        replica = rig.policy(revision="p-ftw", marker=False, extra=[local])
        assert rig.activate(sites, [shipped], "r1", expected="none",
                            allow_test_rules=False)["result"] == "accepted"
        rig.start()
        record["legitimate"] = corpus(rig)
        assert rig.activate(sites, [replica], "r-ftw")["result"] == "accepted"
        record["regression"] = ftw(rig, source)
        assert rig.activate(sites, [shipped], "r-load", allow_test_rules=False)["result"] == "accepted"
        direct = f"https://origin-a.example.test:{rig.port('origin-a')}"
        protected = f"https://a.example.test:{rig.url_port}"
        listed = {case for cases in EXPLAINED.values() for case in cases}
        record["regression"]["explained"] = EXPLAINED
        record["regression"]["unexplained"] = sorted(set(record["regression"]["mismatches"]) - listed)
        record["comparison"] = {"direct": k6(rig, direct, a.seconds, a.rate),
                                "protected": k6(rig, protected, a.seconds, a.rate),
                                "differences": "direct path: one TLS leg, no inspection; same host and origin"}

        attack = "/items?id=1%27%20OR%20%271%27=%271"

        def enforced():
            status, _, _, case = rig.request(attack)
            return {"shippedRuleDenial": status, "originReceipts": len(rig.receipts(case))}

        def disturb():
            events = []
            time.sleep(a.soak / 3)
            result = rig.activate(sites, [shipped], "r-soak", allow_test_rules=False)
            events.append({"at": stamp(), "event": "policy reload", "result": result["result"], **enforced()})
            time.sleep(a.soak / 3)
            events.append({"at": stamp(), "event": "origin paused"})
            rig.compose("pause", "origin-a")
            events.append({"at": stamp(), "event": "during outage", "shippedRuleDenial": rig.request(attack)[0]})
            time.sleep(10)
            rig.compose("unpause", "origin-a")
            events.append({"at": stamp(), "event": "origin resumed"})
            return events

        record["soak"] = k6(rig, protected, a.soak, a.rate, disturb)
        times = {e["event"]: seconds_of(e["at"]) for e in record["soak"]["events"]}
        other, when = {}, []
        for line in rig.dispatches():
            at, status = seconds_of(line["time"][:19] + "Z"), line["status"]
            outage = times["origin paused"] - 2 <= at <= times["origin resumed"] + 5
            if status not in (200, 403) and line["revision"] in ("r-load", "r-soak") and not outage:
                other[str(status)] = other.get(str(status), 0) + 1
                when.append(at - times["origin resumed"])
        record["soak"]["errorsOutsideOutage"] = {
            "byStatus": other, "secondsAfterResume": [min(when), max(when)] if when else []}
        record["soak"]["afterwards"] = {**enforced(), "control": rig.request("/")[0]}
    finally:
        record["finishedAt"] = stamp()
        Path(a.out).write_text(json.dumps(record, indent=1) + "\n")
        rig.stop()
    return 1 if record["regression"]["unexplained"] else 0


if __name__ == "__main__":
    sys.exit(main())
