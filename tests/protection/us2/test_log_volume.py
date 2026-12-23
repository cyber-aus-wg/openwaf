"""The gateway's log tmpfs is owned by the gateway user and private (defect found by the coordinator).

Docker 28 mounts an unspecified tmpfs as 755 root, so uid 101 cannot write the
dispatch log and activation fails. The mount must declare its owner and mode.
These cases start the same container that activation uses.
"""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig"))
from rig import ROOT, Material  # noqa: E402

sys.path.insert(0, str(ROOT / "deploy/gateway/validation"))
import activate  # noqa: E402
import render  # noqa: E402


class LogVolume(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.material = Material()
        cls.addClassCleanup(cls.material.close)
        cls.gid = os.getgid()

    def exec(self, name, *command, user=None):
        flags = ["--user", user] if user else []
        return activate.docker("exec", *flags, name, *command)

    def test_log_directory_is_owned_by_the_gateway_user_and_private(self):
        with activate.container(self.material.dir, self.gid) as name:
            done = self.exec(name, "stat", "-c", "%a %u %g", render.LOGS)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(done.stdout.strip(), f"750 101 {self.gid}")

    def test_gateway_user_can_write_the_dispatch_log(self):
        with activate.container(self.material.dir, self.gid) as name:
            done = self.exec(name, "sh", "-c", f"echo record > {render.LOGS}/dispatch.log && cat {render.LOGS}/dispatch.log",
                             user=f"101:{self.gid}")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(done.stdout.strip(), "record")


if __name__ == "__main__":
    unittest.main()
