#!/usr/bin/env python3
"""Synthetic material for the HOST-04 run: a releasable policy (no test-only rules)."""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tests/protection/rig"))

from rig import Material  # noqa: E402

target = Path(sys.argv[1])
material = Material()
try:
    site = material.site("site-a")
    site["origin"]["address"] = "203.0.113.30"
    (material.dir / "site.json").write_text(json.dumps(
        {"schemaVersion": "1.0.0", "revision": "site-r1", "expectedActiveRevision": "none", "sites": [site]}))
    shutil.copytree(material.policy(marker=False), material.dir / "bundle")
    shutil.copytree(material.dir, target, dirs_exist_ok=True)
finally:
    material.close()
