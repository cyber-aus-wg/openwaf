#!/usr/bin/env python3
"""Write synthetic feed-health.json and patch-deadlines.json for TEST-VUL-10 and TEST-VUL-12.

Output goes to the ignored evidence/ folder. It shows the logic on fixtures, not a site.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/maintenance/assessment"))
import assessment as a  # noqa: E402

out = ROOT / "evidence/maintenance" / (sys.argv[1] if len(sys.argv) > 1 else "fixture-run")
out.mkdir(parents=True, exist_ok=True)
feed = json.loads((ROOT / "tests/maintenance/fixtures/valid/advisory-snapshot.json").read_text())
assets = {"gateway": ["online-service"]}
reports = [{"assetId": "gateway", "assessedAt": "2026-12-22T00:30:00Z", "status": "ok", "supported": True}]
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
print(out.relative_to(ROOT))
