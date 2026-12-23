"""SC-002-02 (T014): faulty and valid candidates run separately, then clean-up.

Synthetic origin, run by the implementer. WAF-01 step 8 and independent
adjudication are not covered. With OPENWAF_EVIDENCE=FILE the redacted record of
the run is written there, including one that stops at a failed assertion.
"""
import hashlib
import json
import os
import shutil
import sys
import time
import unittest
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig"))
from rig import MARKER, Rig  # noqa: E402
from test_policy import JSON, stamp  # noqa: E402

import bundle  # noqa: E402


class Criterion(unittest.TestCase):
    def setUp(self):
        self.rig = Rig("sc2")
        self.addCleanup(self.rig.stop)
        self.record = {"criterion": "SC-002-02", "startedAt": stamp(timedelta()), "origin": "synthetic",
                       "completed": False, "steps": []}
        self.addCleanup(self.save)

    def save(self):
        if os.environ.get("OPENWAF_EVIDENCE"):
            Path(os.environ["OPENWAF_EVIDENCE"]).write_text(json.dumps(self.record, indent=2) + "\n")

    def ask(self, step, marked=False, path="/goat"):
        """One write and its three records: decision, dispatch and origin receipt."""
        status, headers, _, case = self.rig.request(path, method="POST", body="{}",
                                                    headers={**JSON, **(MARKER if marked else {})})
        dispatch = self.rig.last_dispatch(headers)
        found = {"step": step, "request": headers["X-Request-Id"], "marked": marked, "status": status,
                 "rules": self.rig.rules(headers["X-Request-Id"]), "dispatched": dispatch["upstream"] != "",
                 "originReceipts": len(self.rig.receipts(case)), "revision": dispatch["revision"],
                 "policy": dispatch["policy"], "mode": dispatch["mode"]}
        self.record["steps"].append(found)
        return found

    def denied(self, step, rule, **request):
        found = self.ask(step, **request)
        self.assertEqual((found["status"], found["dispatched"], found["originReceipts"]), (403, False, 0), found)
        self.assertIn(rule, found["rules"])

    def allowed(self, step, **request):
        found = self.ask(step, **request)
        self.assertEqual((found["status"], found["dispatched"], found["originReceipts"]), (200, True, 1), found)

    def candidate(self, step, bundles, expect, **options):
        before = self.rig.ready()
        sites = [self.rig.site("site-a"), self.rig.site("site-b")]
        result = self.rig.activate(sites, bundles, f"r-{step}", **options)
        self.record["steps"].append({"step": step, "validation": result, "readyAfter": self.rig.ready()})
        self.assertEqual(result["result"], "accepted" if expect is None else "rejected", result)
        if expect:
            self.assertTrue(any(r.startswith(expect) for r in result["reasons"]), result["reasons"])
            self.assertEqual(result["effectiveDigest"], result["expectedActiveDigest"])
            self.assertEqual(self.rig.ready(), before)

    def broken(self, name, edit, resign=True):
        folder = self.rig.policy(revision=f"p-{name}")
        edit(folder)
        if resign:
            bundle.refresh(folder, self.rig.key)
        return folder

    def test_candidates_run_separately_and_the_approved_policy_is_restored(self):
        rig = self.rig
        approved = rig.policy(revision="p-approved")
        sites = [rig.site("site-a"), rig.site("site-b")]
        first = rig.activate(sites, [approved], "r-first", expected="none")
        self.record["steps"].append({"step": "first", "validation": first})
        self.assertEqual(first["result"], "accepted", first)
        rig.start()

        rules = "rules/synthetic-marker.conf"
        def replace(old, new):
            return lambda f: (f / rules).write_text((f / rules).read_text().replace(old, new))

        faults = [
            ("signature", "SIGNATURE", self.broken("signature", lambda f: (f / "policy.sig").write_bytes(b"0" * 64),
                                                   resign=False), {}),
            ("missing", "RULE_FILE", self.broken("missing", lambda f: (f / rules).unlink(), resign=False), {}),
            ("syntax", "SYNTAX", self.broken("syntax", replace("deny,", "nosuchaction,deny,")), {}),
            ("behaviour", "PROBE", self.broken("behaviour", replace("@streq", "@nosuchoperator")), {}),
            ("detect", "DETECTION_MODE", rig.policy(revision="p-detect", mode="detect"), {}),
            ("stale", "STALE_REVISION", approved, {"expected": "r-older"})]
        for step, reason, folder, options in faults:
            with self.subTest(step):
                self.candidate(step, [folder], reason, **options)
                self.denied(f"{step}: marked", 100001, marked=True)
                self.allowed(f"{step}: control")

        exception = {"site": "site-a", "route": "/goat", "ruleId": 100001, "reason": "synthetic",
                     "approver": "fixture-approver", "expiresAt": stamp(timedelta(hours=1))}
        self.candidate("exception", [rig.policy(revision="p-exception", exceptions=[exception])], None)
        self.allowed("exception: marked", marked=True)

        # Reinstall the approved production policy: no test rule, no exception.
        self.candidate("restore", [rig.policy(revision="p-production", marker=False)], None,
                       allow_test_rules=False)
        self.denied("restore: shipped rule", 942100, path="/goat?id=1%27%20OR%20%271%27=%271")
        self.allowed("restore: marker is inert", marked=True)
        self.allowed("restore: control")

        current = (rig.state / "current").resolve()
        files = sorted(current.glob("*.conf")) + sorted(current.glob("policies/*/*.conf"))
        effective = {p.relative_to(current).as_posix(): p.read_text() for p in files}
        for name, text in effective.items():
            self.assertNotIn("ctl:ruleRemoveById", text, name)
            self.assertNotIn("100001", text, name)
        self.record["effective"] = {"ready": rig.ready(),
                                    "files": {n: {"sha256": hashlib.sha256(t.encode()).hexdigest(), "text": t}
                                              for n, t in effective.items()}}
        self.record["completed"] = True


if __name__ == "__main__":
    unittest.main()
