"""FR-009-02 / CON-02: reject unverified publish output before Docker runs.

Fixtures are generated at test time in temporary directories outside the
checkout. Docker is replaced by a recording script except in the one real
assembly test, which uses FROM scratch and tags images openwaf-009-asm-*.
"""
import hashlib
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/consolidation"))

import publish  # noqa: E402

REVISION = "a" * 40
OTHER_REVISION = "b" * 40
ARCH = "linux/amd64"
TAG_PREFIX = "openwaf-009-asm-publish-"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def make_output(root, files=None, revision=REVISION, architecture=ARCH, write_result=True):
    """Create a runtime output directory with a publish result listing its files."""
    files = files if files is not None else {"bin/app": b"synthetic runtime payload\n"}
    out = Path(root) / "out"
    out.mkdir(parents=True)
    entries = []
    for relative, data in files.items():
        target = out / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        target.chmod(0o755)
        entries.append({"path": relative, "sha256": sha256(data), "size": len(data), "mode": "0755"})
    if write_result:
        result = {"schema": "openwaf.publish-result/1", "revision": revision,
                  "architecture": architecture, "outputs": entries}
        (out / publish.RESULT_NAME).write_text(json.dumps(result, indent=2))
    return out


def make_fake_docker(root):
    """A docker stand-in that records each invocation and succeeds."""
    log = Path(root) / "docker-calls.log"
    script = Path(root) / "fake-docker"
    script.write_text(f'#!/bin/sh\necho "$@" >> "{log}"\nexit 0\n')
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    return script, log


class PublishVerificationTests(unittest.TestCase):

    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)
        self.fake, self.log = make_fake_docker(self.root)

    def tearDown(self):
        self._dir.cleanup()

    def assert_rejected_before_docker(self, output):
        with self.assertRaises(publish.PublishRejected):
            publish.assemble_image(output, REVISION, ARCH, "openwaf-009-asm-publish-x",
                                   docker=str(self.fake))
        self.assertFalse(self.log.exists(), "Docker was invoked for a rejected publish result")

    def test_withheld_publish_result_is_rejected_before_docker(self):
        output = make_output(self.root, write_result=False)
        self.assert_rejected_before_docker(output)

    def test_stale_result_from_another_commit_is_rejected_before_docker(self):
        output = make_output(self.root, revision=OTHER_REVISION)
        self.assert_rejected_before_docker(output)

    def test_result_for_another_architecture_is_rejected_before_docker(self):
        output = make_output(self.root, architecture="linux/arm64")
        self.assert_rejected_before_docker(output)

    def test_output_changed_after_publish_is_rejected_before_docker(self):
        output = make_output(self.root)
        (output / "bin/app").write_bytes(b"replaced after publish\n")
        self.assert_rejected_before_docker(output)

    def test_unlisted_output_is_rejected_before_docker(self):
        output = make_output(self.root)
        (output / "bin/extra").write_bytes(b"not in the publish result\n")
        self.assert_rejected_before_docker(output)

    def test_valid_output_assembles_once_offline(self):
        output = make_output(self.root)
        publish.assemble_image(output, REVISION, ARCH, "openwaf-009-asm-publish-x",
                               docker=str(self.fake))
        calls = self.log.read_text().splitlines()
        self.assertEqual(len(calls), 1)
        self.assertIn("--network none", calls[0])


class RealAssemblyTests(unittest.TestCase):
    """Real Docker build of an inert FROM scratch image with no build network."""

    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)
        self.tag = TAG_PREFIX + uuid.uuid4().hex[:12]

    def tearDown(self):
        subprocess.run(["docker", "rmi", "-f", self.tag], capture_output=True, check=False)
        self._dir.cleanup()

    def test_real_docker_assembles_valid_output_with_network_none(self):
        output = make_output(self.root)
        result = publish.assemble_image(output, REVISION, ARCH, self.tag)
        self.assertEqual(result.returncode, 0)
        inspect = subprocess.run(["docker", "image", "inspect", self.tag], capture_output=True)
        self.assertEqual(inspect.returncode, 0, "assembled image not found")


if __name__ == "__main__":
    unittest.main()
