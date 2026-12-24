"""T025: the backup worker is scoped. Static checks of the unit; the behaviour is
observed on a test VM by tests/maintenance/host/run-t025.sh.
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEBIAN = ROOT / "deploy/debian"


def settings(path):
    found = {}
    for line in path.read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            key, value = line.split("=", 1)
            found.setdefault(key, []).append(value)
    return found


class BackupUnit(unittest.TestCase):
    def test_the_worker_is_its_own_identity_with_a_private_export_and_credential(self):
        unit = settings(DEBIAN / "systemd/openwaf-backup.service")
        for key, value in (("DynamicUser", "yes"), ("StateDirectory", "openwaf-backup"),
                           ("StateDirectoryMode", "0700"), ("UMask", "0077"), ("NoNewPrivileges", "yes"),
                           ("ProtectSystem", "strict"), ("CapabilityBoundingSet", ""),
                           ("SupplementaryGroups", "openwaf-export"),
                           ("LoadCredential", "repository-password:/etc/openwaf/backup.password")):
            with self.subTest(key):
                self.assertEqual(unit.get(key), [value])
        self.assertIn("tools/recovery/backup_job.py", unit["ExecStart"][0])
        self.assertNotIn("User", unit)

    def test_the_source_export_group_is_declared(self):
        self.assertIn("g openwaf-export", (DEBIAN / "sysusers.d/openwaf-backup.conf").read_text())


if __name__ == "__main__":
    unittest.main()
