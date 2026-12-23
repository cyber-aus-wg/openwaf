"""T016 and T018 (TEST-INV-10): the host collector records a failed image per container.

A fake docker (three running containers, one whose image inspect fails) and fake
dpkg-query and uname stand on PATH. Nothing here touches the real daemon.
FR-001-01, INV-10.
"""
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
COLLECT = ROOT / "tools/inventory/collect.py"

FAKE_DOCKER = r'''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
broken = os.environ.get("FAKE_BROKEN_IMAGE", "")
containers = {
    "c1": {"image": "img-gateway", "service": "gateway"},
    "c2": {"image": "img-stale", "service": "logging"},
    "c3": {"image": "img-sink", "service": "sink"},
}
images = {
    "img-gateway": {"version": "1.0", "digest": "sha256:" + "a" * 64},
    "img-sink": {"version": "2.0", "digest": "sha256:" + "b" * 64},
    "img-stale": {"version": "3.0", "digest": "sha256:" + "c" * 64},
}
if args == ["ps", "-q"]:
    if os.environ.get("FAKE_PS_FAILS"):
        sys.stderr.write("Cannot connect to the Docker daemon\n"); sys.exit(1)
    print("\n".join(containers)); sys.exit(0)
if args[:1] == ["inspect"]:
    cid = args[1]
    if cid == broken:
        sys.stderr.write("Error: No such object\n"); sys.exit(1)
    c = containers[cid]
    print(json.dumps([{"Name": "/" + cid, "Image": c["image"],
                       "Config": {"Labels": {"com.docker.compose.service": c["service"]}}}]))
    sys.exit(0)
if args[:2] == ["image", "inspect"]:
    img = images.get(args[2])
    if img is None:
        sys.stderr.write("Error: No such image\n"); sys.exit(1)
    print(json.dumps([{"Config": {"Labels": {"org.opencontainers.image.version": img["version"]}},
                       "RepoDigests": ["registry.example/app@" + img["digest"]]}]))
    sys.exit(0)
sys.stderr.write("unexpected docker call: %r\n" % args); sys.exit(2)
'''

FAKE_DPKG = r'''#!/bin/sh
printf 'installed\topenssl\t3.5.1-1\n'
printf 'installed\tcurl\t8.0.0-1\n'
'''

FAKE_UNAME = "#!/bin/sh\necho 6.1.0-synthetic\n"


class CollectRecordsFailedImagePerContainer(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.bin = Path(holder.name)
        for name, body in (("docker", FAKE_DOCKER), ("dpkg-query", FAKE_DPKG), ("uname", FAKE_UNAME)):
            path = self.bin / name
            path.write_text(body)
            path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    def collect(self, **env):
        environment = {**os.environ, "PATH": f"{self.bin}:{os.environ['PATH']}", **env}
        run = subprocess.run([sys.executable, "-I", "-B", str(COLLECT), "--site", "synthetic-site",
                              "--asset", "synthetic-host"],
                             capture_output=True, text=True, timeout=60, env=environment)
        return run.returncode, json.loads(run.stdout) if run.stdout.strip() else None, run.stderr

    def test_one_failing_inspect_is_recorded_and_the_other_images_are_kept(self):
        code, document, stderr = self.collect(FAKE_BROKEN_IMAGE="c2")
        self.assertIsNotNone(document, stderr)
        sources = document["sources"]
        self.assertEqual(sources["dpkg"]["status"], "ok")
        self.assertEqual(sources["kernel"]["status"], "ok")
        images = sources["images"]
        self.assertEqual(images["status"], "failed")
        self.assertEqual(sorted(i["component"] for i in images["items"]), ["gateway", "sink"])
        self.assertTrue(all(i.get("digest", "").startswith("sha256:") for i in images["items"]))
        self.assertEqual(images["failures"], [{"container": "c2", "error": "CalledProcessError"}])
        self.assertEqual(code, 1)

    def test_no_failing_container_leaves_the_images_source_ok(self):
        code, document, stderr = self.collect()
        self.assertIsNotNone(document, stderr)
        self.assertEqual(document["sources"]["images"]["status"], "ok")
        self.assertEqual(document["sources"]["images"].get("failures", []), [])
        self.assertEqual(len(document["sources"]["images"]["items"]), 3)
        self.assertEqual(code, 0)

    def test_a_failed_container_list_is_still_a_failed_source_with_no_items(self):
        code, document, _ = self.collect(FAKE_PS_FAILS="1")
        self.assertEqual(document["sources"]["images"]["status"], "failed")
        self.assertEqual(document["sources"]["images"]["items"], [])
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
