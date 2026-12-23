"""Owner-approved limits: the tracked template is shaped for the owner and refused until filled (review H-10).

The template carries no values. A bundle built from it must be refused as
LIMITS, and a filled copy with synthetic numbers must load. Real values are the
application owner's and are signed off the appliance; none are set here.
"""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "deploy/gateway/validation"))
sys.path.insert(0, str(ROOT / "tests/protection/rig"))

import bundle  # noqa: E402
from rig import Material  # noqa: E402

TEMPLATE = ROOT / "policies/gateway/limits.template.json"
KEYS = ("bodyBytes", "connectSeconds", "readSeconds")


class Template(unittest.TestCase):
    def test_template_has_exactly_the_documented_shape(self):
        data = json.loads(TEMPLATE.read_text())
        self.assertEqual(set(data), {"defaults", "maximums"})
        for part in ("defaults", "maximums"):
            self.assertEqual(set(data[part]), set(KEYS), part)

    def test_template_carries_no_values(self):
        data = json.loads(TEMPLATE.read_text())
        self.assertTrue(all(data[part][key] is None for part in ("defaults", "maximums") for key in KEYS))

    def test_check_limits_refuses_the_template(self):
        with self.assertRaises(bundle.Refused) as refused:
            bundle.check_limits(json.loads(TEMPLATE.read_text()))
        self.assertTrue(any(r.startswith("LIMITS") for r in refused.exception.reasons), refused.exception.reasons)


class Bundles(unittest.TestCase):
    """The build command accepts the file; the load refuses the whole bundle, so nothing is offered."""

    @classmethod
    def setUpClass(cls):
        cls.material = Material()
        cls.addClassCleanup(cls.material.close)

    def build(self, limits):
        m = self.material
        folder = Path(tempfile.mkdtemp(prefix="limits-", dir=m.dir))
        target = folder / "bundle"
        bundle.build(target, [ROOT / "policies/gateway/baseline"], "policy-l", "l1", m.key,
                     approver="fixture-approver", approved_at="2026-12-01T00:00:00Z", limits=limits)
        return target

    def load(self, target):
        return bundle.load(target, self.material.pub, datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))

    def test_template_bundle_is_refused_as_limits(self):
        target = self.build(json.loads(TEMPLATE.read_text()))
        with self.assertRaises(bundle.Refused) as refused:
            self.load(target)
        self.assertTrue(any(r.startswith("LIMITS") for r in refused.exception.reasons), refused.exception.reasons)

    def test_filled_synthetic_values_load(self):
        values = {"defaults": {"bodyBytes": 1000, "connectSeconds": 1, "readSeconds": 2},
                  "maximums": {"bodyBytes": 2000, "connectSeconds": 3, "readSeconds": 4}}
        loaded = self.load(self.build(values))
        self.assertEqual(loaded["limits"], values)


if __name__ == "__main__":
    unittest.main()
