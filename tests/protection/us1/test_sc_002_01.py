"""SC-002-01 observed with curl and OpenSSL, against synthetic origins only.

One intended change per write and no cross-site dispatch, counted from the origin
receipts. No application owner has agreed critical workflows, so this cannot
conclude SC-002-01. Set OPENWAF_EVIDENCE to keep the redacted record.
"""
import json
import os
import subprocess
import sys
import time
import unittest
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig"))
from rig import HOSTS, Rig  # noqa: E402


class SuccessCriterion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rig = Rig("us1")
        cls.addClassCleanup(cls.rig.stop)
        sites = [cls.rig.site("site-a"), cls.rig.site("site-b")]
        result = cls.rig.activate(sites, [cls.rig.policy()], "r1", expected="none")
        assert result["result"] == "accepted", result
        cls.rig.start()

    def curl(self, site, path, *extra):
        case = uuid.uuid4().hex
        host, port = HOSTS[site], self.rig.url_port
        done = subprocess.run(
            ["curl", "-sS", "--noproxy", "*", "--cacert", self.rig.dir / "ca.crt",
             "--resolve", f"{host}:{port}:127.0.0.1", "-H", f"X-Case-Id: {case}", "-o", os.devnull,
             "-w", "%{http_code}", *extra, f"https://{host}:{port}{path}"],
            capture_output=True, text=True, timeout=30)
        time.sleep(0.3)
        return done.stdout, len(self.rig.receipts(case)), len(self.rig.receipts(case, "origin-b"))

    def identity(self, host):
        done = subprocess.run(
            ["openssl", "s_client", "-connect", f"127.0.0.1:{self.rig.url_port}", "-servername", host,
             "-verify_hostname", host, "-CAfile", str(self.rig.dir / "ca.crt"), "-verify_return_error"],
            input="", capture_output=True, text=True, timeout=30)
        return done.returncode == 0 and "Verify return code: 0 (ok)" in done.stdout

    def test_each_write_lands_once_on_its_own_site(self):
        record = {"startedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "origin": "synthetic",
                  "verdict": "none: no critical workflows agreed by an application owner", "observations": []}

        def observe(case, what, got, want):
            record["observations"].append({"case": case, "what": what, "observed": got, "expected": want})
            with self.subTest(case=case, what=what):
                self.assertEqual(got, want)

        write = ("-X", "POST", "-H", "Content-Type: application/json", "--data", "{}")
        for site, a, b in (("site-a", 1, 0), ("site-b", 0, 1)):
            observe("TLS-01", f"{site} public identity verifies", self.identity(HOSTS[site]), True)
            observe("NET-03", f"{site} write reaches its own origin once", list(self.curl(site, "/goat", *write)),
                    ["200", a, b])
        observe("TLS-01", "an unregistered name gets no verified session",
                self.identity("unknown.example.test"), False)
        observe("API-03", "a lost response is not replayed", list(self.curl("site-a", "/interrupt", *write)),
                ["502", 1, 0])
        self.rig.compose("pause", "origin-a")
        try:
            status = self.curl_status_only("site-a")
            observe("RES-02", "a stopped origin gives a gateway error, not a block", status in ("502", "504"), True)
        finally:
            self.rig.compose("unpause", "origin-a")
            self.rig.wait_ready()
        observe("RES-02", "control after recovery", list(self.curl("site-a", "/")), ["200", 1, 0])
        if os.environ.get("OPENWAF_EVIDENCE"):
            Path(os.environ["OPENWAF_EVIDENCE"]).write_text(json.dumps(record, indent=1) + "\n")

    def curl_status_only(self, site):
        host, port = HOSTS[site], self.rig.url_port
        return subprocess.run(
            ["curl", "-sS", "--noproxy", "*", "--cacert", self.rig.dir / "ca.crt", "--resolve",
             f"{host}:{port}:127.0.0.1", "-o", os.devnull, "-w", "%{http_code}", f"https://{host}:{port}/"],
            capture_output=True, text=True, timeout=30).stdout


if __name__ == "__main__":
    unittest.main()
