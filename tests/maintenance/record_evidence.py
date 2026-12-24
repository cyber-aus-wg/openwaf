#!/usr/bin/env python3
"""Write synthetic evidence for TEST-VUL-10, TEST-VUL-11, TEST-VUL-12 and TEST-BAK-10:
feed-health.json, scan-coverage.json, patch-deadlines.json and backup-manifest.json.

Output goes to the ignored evidence/ folder. It shows the logic on fixtures, not a site.
"""
import json
import sqlite3
import sys
import tempfile
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/maintenance/assessment"))
import assessment as a  # noqa: E402

out = ROOT / "evidence/maintenance" / (sys.argv[1] if len(sys.argv) > 1 else "fixture-run")
out.mkdir(parents=True, exist_ok=True)
feed = json.loads((ROOT / "tests/maintenance/fixtures/valid/advisory-snapshot.json").read_text())
assets = {"gateway": ["online-service"]}
reports = [{"assetId": "gateway", "assessedAt": "2026-12-22T00:30:00Z", "status": "ok", "supported": True,
            "feedSha256": feed["feedSha256"]}]
steps = [("healthy", feed, "2026-12-22T01:00:00Z"),
         ("failed-refresh", a.refresh(feed, "2026-12-22T06:00:00Z", error="synthetic timeout"), "2026-12-22T06:00:00Z")]
steps.append(("recovered", a.refresh(steps[1][1], "2026-12-22T07:00:00Z", data=b"synthetic",
                                     published="2026-12-22T07:00:00Z", expires="2026-12-29T00:00:00Z"),
              "2026-12-22T01:00:00Z"))
(out / "feed-health.json").write_text(json.dumps(
    [{"step": s, "feed": f, "coverage": a.coverage(assets, reports, f, [], now)} for s, f, now in steps], indent=2))
cases = [{"classes": ["online-service"], "severity": "critical", "exploit": False,
          "releasedAt": "2026-03-01T09:00:00Z", "discoveredAt": "2026-03-02T04:00:00Z"},
         {"classes": ["other-application"], "severity": "low", "exploit": False,
          "releasedAt": "2026-01-31T00:00:00Z", "discoveredAt": "2026-02-01T00:00:00Z"}]
(out / "patch-deadlines.json").write_text(json.dumps(
    [{"input": c, **a.deadline(c, None)} for c in cases], indent=2))

sys.path.insert(0, str(ROOT / "tools/maintenance/assessment"))
import assess  # noqa: E402


def canned(command):
    """A current container report in Trivy's shape. No scanner or image is contacted."""
    if "--version" in command:
        return json.dumps({"Version": "0.77.0", "VulnerabilityDB": {"UpdatedAt": "2026-12-22T00:00:00Z"}})
    return json.dumps({"Metadata": {"RepoDigests": [image]}, "Results": [{"Class": "os-pkgs", "Packages": [{}]}]})


image = "registry.invalid/gateway@sha256:" + "a" * 64
with tempfile.TemporaryDirectory() as folder:
    firmware = Path(folder) / "switch.json"
    firmware.write_text(json.dumps({"assetId": "switch", "assessedAt": "2026-12-22T00:30:00Z", "supported": False,
                                    "findings": []}))
    enrolled = [{"assetId": "gateway", "classes": ["online-service"], "kind": "image", "target": image},
                {"assetId": "host", "classes": ["exposed-server-os"], "kind": "vendor",
                 "target": str(Path(folder) / "absent.json")},
                {"assetId": "switch", "classes": ["exposed-device-os"], "kind": "vendor", "target": str(firmware)}]
    report = assess.assess(enrolled, [(feed, [])], [feed["source"]], [], "2026-12-22T01:00:00Z", canned,
                           owner="synthetic-owner")
(out / "scan-coverage.json").write_text(json.dumps(report, indent=2))

sys.path.insert(0, str(ROOT / "tools/recovery"))
import backup_job  # noqa: E402
import recovery  # noqa: E402

with tempfile.TemporaryDirectory() as folder:
    folder = Path(folder)
    (folder / "site").mkdir()
    for name in recovery.FILE_MEMBERS:
        (folder / "site" / name).write_text(f"synthetic {name}\n")
    with closing(sqlite3.connect(folder / "identity.sqlite3")) as database, database:
        database.execute("create table record(label text)")
    (folder / "password").write_text("synthetic-fixture-only\n")
    recovery.Repository(folder / "repo", folder / "password").init()
    config = {"repository": str(folder / "repo"), "passwordFile": str(folder / "password"),
              "site": str(folder / "site"), "database": str(folder / "identity.sqlite3"), "release": "release-a",
              "migrationVersion": "schema-1",
              "revocationsAsOf": "2026-12-22T00:00:00Z", "keyCustodyRef": "secret:recovery/key-a",
              "state": str(folder / "state")}
    backup_job.run(config, "2026-12-22T01:00:00Z")
    (out / "backup-manifest.json").write_text((folder / "state/backup-manifest.json").read_text())
print(out.relative_to(ROOT))
