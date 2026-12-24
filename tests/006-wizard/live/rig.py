#!/usr/bin/env python3
"""The 003 disposable management stack with the setup API layered on it.

    rig.py [run COMMAND...]    start, run COMMAND with OPENWAF_E2E_* set, remove

Uses the shipped images, fragments, proxy template and identity configuration. Test-only, as in the 003 rig:
synthetic identities, loopback, and an activation folder whose status file is written here in place of the
001 host service. Nothing is activated.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tests/administration/access"))
import rig  # noqa: E402

FRAGMENT = ROOT / "deploy/setup/compose.yaml"
STATUS = {"activeRevision": "none", "activeSite": None, "trustReferences": [], "policies": [],
          "origins": [{"address": "web01.example.com.au", "port": 443}]}


class Stack(rig.Stack):
    def _base(self):
        base = super()._base()
        override = base.index(str(self.folder / "override.yaml")) - 1
        return [*base[:override], "-f", str(FRAGMENT), *base[override:]]

    def _prepare(self):
        # One name per run: a fixed one let a run inherit another run's identity database, whose key differs.
        self.project = f"openwaf-006-test-{os.getpid()}"
        super()._prepare()
        rig.run("docker", "build", "--quiet", "--file", str(ROOT / "deploy/setup/images/setup-api/Dockerfile"),
                "--tag", "openwaf/setup-api:local", str(ROOT))
        self.env["OPENWAF_SETUP_IMAGE"] = rig.run("docker", "image", "inspect", "--format",
                                                  "{{index .RepoDigests 0}}", "openwaf/setup-api:local").strip()
        activation = self.site / "activation"
        for name in ("requests", "candidates", "results"):
            (activation / name).mkdir(parents=True)
        (activation / "results/status.json").write_text(json.dumps(STATUS))
        (activation / "results/status.json").chmod(0o644)
        activation.chmod(0o755)
        (activation / "results").chmod(0o755)
        # As tmpfiles.d does on a host: the two written folders belong to the reserved setup API user.
        self._own("8060:8060", "/activation/requests", "/activation/candidates")

    def _own(self, owner, *paths):
        rig.run("docker", "run", "--rm", "--network", "none", "--user", "0", "--volume",
                f"{self.site / 'activation'}:/activation", "--entrypoint", "chown", self.images["management"],
                "-R", owner, *paths)

    def __exit__(self, *details):
        if hasattr(self, "images") and (self.site / "activation").is_dir():
            try:
                self._own(f"{os.getuid()}:{os.getgid()}", "/activation")
            except (RuntimeError, subprocess.SubprocessError) as error:
                print(f"cleanup: {error}", file=sys.stderr)
        super().__exit__(*details)


rig.Stack = Stack
if __name__ == "__main__":
    sys.exit(rig.main(sys.argv[1:]))
