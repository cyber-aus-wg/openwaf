"""001 installs the 005 host jobs (T007): prerequisites first, then code, units and state."""
import hashlib
import io
import json
import shutil
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "deploy/debian"))

import install_host_jobs as installer  # noqa: E402

FRAGMENT = json.loads((ROOT / "deploy/maintenance/host-jobs.json").read_text())


class Install(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.tmp = Path(holder.name)
        self.root = self.tmp / "host"
        self.versions = {"trivy": "0.77.0"}

    def install(self, source=ROOT, **options):
        return installer.install(source, self.root, version_of=self.versions.get,
                                 present=lambda name: True, **options)

    def test_copies_code_and_units_and_protects_state(self):
        report = self.install()
        for unit in FRAGMENT["units"]:
            self.assertEqual((ROOT / "ops/systemd" / unit).read_bytes(),
                             (self.root / "etc/systemd/system" / unit).read_bytes())
        self.assertTrue((self.root / "opt/openwaf/tools/maintenance/assessment/job.py").is_file())
        self.assertTrue((self.root / "opt/openwaf/tools/contracts.py").is_file())
        self.assertEqual([], list((self.root / "opt/openwaf").rglob("__pycache__")))
        self.assertEqual(0o700, (self.root / "var/lib/openwaf/maintenance").stat().st_mode & 0o777)
        self.assertEqual(FRAGMENT["siteFiles"], report["missingSiteFiles"])
        self.assertFalse((self.root / "etc/openwaf").exists(), "site values are never created")

    def test_a_missing_or_different_tool_installs_nothing(self):
        for version in (None, "0.76.0"):
            self.versions["trivy"] = version
            with self.assertRaises(installer.Refused):
                self.install()
            self.assertFalse(self.root.exists())

    def test_scanner_comes_only_from_the_pinned_archive(self):
        self.versions.clear()
        archive = self.tmp / "trivy.tar.gz"
        with tarfile.open(archive, "w:gz") as bundle:
            entry = tarfile.TarInfo("trivy")
            entry.size = 4
            bundle.addfile(entry, io.BytesIO(b"fake"))
        with self.assertRaises(installer.Refused):
            self.install(trivy_archive=archive)
        self.assertFalse(self.root.exists())
        self.install(trivy_archive=archive, checksum=hashlib.sha256(archive.read_bytes()).hexdigest())
        binary = self.root / "usr/local/bin/trivy"
        self.assertEqual((b"fake", 0o755), (binary.read_bytes(), binary.stat().st_mode & 0o777))

    def test_pin_matches_the_developer_tools(self):
        line = next(l for l in (ROOT / "tools/install-dev-tools.sh").read_text().splitlines()
                    if l.startswith("trivy|"))
        self.assertEqual((line.split("|")[1], line.split("|")[5]),
                         (installer.TRIVY_VERSION, installer.TRIVY_SHA256))

    def test_refuses_a_fragment_that_reaches_outside(self):
        source = self.tmp / "source"
        shutil.copytree(ROOT / "ops", source / "ops")
        (source / "deploy/maintenance").mkdir(parents=True)
        for change in ({"codePaths": ["../secret"]}, {"units": ["../x.service"]}, {"codeRoot": "/opt/../etc"},
                       {"installedBy": "005"}, {"enable": ["ssh.service"]}):
            (source / "deploy/maintenance/host-jobs.json").write_text(json.dumps({**FRAGMENT, **change}))
            with self.subTest(change=change), self.assertRaises(installer.Refused):
                self.install(source=source)
            self.assertFalse(self.root.exists())


if __name__ == "__main__":
    unittest.main()
