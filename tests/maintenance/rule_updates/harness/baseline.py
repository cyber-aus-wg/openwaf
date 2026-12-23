"""Disposable baseline for the 1, 0, 1 proof, built on the 002 rig (imported read only).

The gateway, its synthetic origins and their certificates are created per run and removed by stop().
The observation of each step is taken from three separate records: the gateway's decision, its
dispatch record and the origin's receipts. Needs Docker and OpenSSL; absence is an error.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tests/protection/rig"))
from rig import MARKER, Rig  # noqa: E402

JSON = {"Content-Type": "application/json"}


class Baseline:
    def __init__(self, project="008-t004"):
        self.rig = Rig(project)

    def start(self):
        rig = self.rig
        policy = rig.policy(revision="p-baseline")
        sites = [rig.site("site-a"), rig.site("site-b")]
        result = rig.activate(sites, [policy], "r-baseline", expected="none")
        if result.get("result") != "accepted":
            raise RuntimeError(f"baseline candidate not accepted: {result}")
        rig.start()

    def observe(self, step, marked):
        """One POST to the protected route. Returns the three records for the step."""
        headers = {**JSON, **(MARKER if marked else {})}
        status, response_headers, _, case = self.rig.request("/goat", method="POST", body="{}", headers=headers)
        dispatch = self.rig.last_dispatch(response_headers)
        return {
            "step": step,
            "status": status,
            "dispatched": dispatch["upstream"] != "",
            "originReceipts": len(self.rig.receipts(case)),
            "rules": self.rig.rules(response_headers["X-Request-Id"]),
            "revision": dispatch.get("revision"),
        }

    def stop(self):
        self.rig.stop()
