"""Disposable control fixtures (T004): real images and containers, built and removed per run.

FR-009-01, CON-01. The observation comes from `docker inspect`, the saved layers and the write
log of a synthetic origin, never from the fixture's own claims. Each deliberately wrong state is
created for real and must not pass. Requires Docker. The gateway candidate is built per run from
deploy/gateway/images/alpine (digest-pinned base); a missing Docker or image is an error, not a
skip. Nothing is published to a public address or left behind.
"""
import shutil
import sys
import tempfile
import unittest
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import observe  # noqa: E402
from control_compare import compare  # noqa: E402

CANDIDATE = HERE.parents[2] / "deploy" / "gateway" / "images" / "alpine"
ALLOWED, CONTROL = b"value=hello", b"value=control"
# Synthetic attack marker the gateway must refuse.
DENIED = b"value=%27%20OR%201%3D1--%20%3Cscript%3Ealert(1)%3C%2Fscript%3E"


class DisposableControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.run_id = "openwaf-009-ctl-" + uuid.uuid4().hex[:8]
        cls.rig = observe.Rig(cls.run_id)
        cls.addClassCleanup(cls.rig.close)
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.work = Path(temporary.name)
        cls.approved = cls.rig.build(HERE / "disposable", "approved")
        cls.gateway = cls.rig.build(CANDIDATE, "gateway")
        cls.rig.start(cls.gateway)
        cls.statuses = [cls.rig.write(body) for body in (ALLOWED, DENIED, CONTROL)]

    def expected(self):
        return {"images": [{"name": "payload", "role": "synthetic-payload", "digest": self.approved,
                            "platform": "linux/amd64"}],
                "listeners": [], "deniedWriteOriginReceipts": 0}

    def verdict(self, image=None):
        observed = self.rig.observe({"payload": image or self.approved}, DENIED)
        return compare(self.expected(), observed)

    def variant(self, tag, extra_name=None, extra=b""):
        context = self.work / tag
        shutil.copytree(HERE / "disposable", context)
        if extra_name:
            (context / "extra").write_bytes(extra)
            with (context / "Dockerfile").open("a") as handle:
                handle.write(f"COPY extra /{extra_name}\n")
        else:
            (context / "payload.json").write_text('{"synthetic": true, "owner": "replaced"}\n')
        return self.rig.build(context, tag)

    def test_1_allow_deny_allow_and_exact_images_pass(self):
        self.assertEqual([200, 403, 200], self.statuses)
        self.assertEqual({ALLOWED: 1, DENIED: 0, CONTROL: 1},
                         {body: self.rig.receipts(body) for body in (ALLOWED, DENIED, CONTROL)})
        self.assertEqual({"verdict": "Passed", "findings": []}, self.verdict())

    def test_2_replaced_payload_fails_on_digest(self):
        result = self.verdict(self.variant("replaced"))
        self.assertEqual("Failed", result["verdict"], result)
        self.assertTrue(any("payload: digest" in f for f in result["findings"]), result)

    def test_3_source_in_a_layer_fails_on_content(self):
        image = self.variant("source", "usr/share/notes.dat", b"#include <stdio.h>\nint main(void){}\n")
        result = self.verdict(image)
        self.assertTrue(any("prohibited content usr/share/notes.dat" in f for f in result["findings"]), result)

    def test_4_published_port_fails_as_an_unexpected_listener(self):
        name = self.rig.publish_extra_listener(self.gateway)
        try:
            result = self.verdict()
        finally:
            self.rig.remove(name)
        self.assertEqual("Failed", result["verdict"], result)
        self.assertTrue(any("unexpected listener" in f for f in result["findings"]), result)

    def test_5_denied_write_reaching_the_origin_fails(self):
        # Deliberately wrong path: straight to the origin, bypassing the gateway. Runs last.
        self.assertEqual(200, self.rig.write(DENIED, target="http://origin:8000"))
        result = self.verdict()
        self.assertEqual("Failed", result["verdict"], result)
        self.assertTrue(any("deniedWriteOriginReceipts 1" in f for f in result["findings"]), result)


if __name__ == "__main__":
    unittest.main()
