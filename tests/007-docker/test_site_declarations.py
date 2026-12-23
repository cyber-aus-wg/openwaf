"""007 T005 · DCK-02: site declarations from environment and YAML are one contract.

Runs the expectations frozen in expected/cases.json against the `site` command of
deploy/docker/openwaf_docker.py. Needs only Python 3; no Docker is started.
Accepted inputs must produce the canonical site 1.0.0 document; refused inputs
must name the code and field, and must write nothing.

Run: python3 -m unittest -v tests/007-docker/test_site_declarations.py
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TOOL = ROOT / "deploy/docker/openwaf_docker.py"
CASES = json.loads((HERE / "expected/cases.json").read_text())["cases"]
EXPECTED = json.loads((HERE / "expected/site-valid.json").read_text())


def site(inputs, out=None):
    command = [sys.executable, "-I", str(TOOL), "site"]
    for path in inputs:
        command += ["--input", str(HERE / path)]
    if out is not None:
        command += ["--out", str(out)]
    return subprocess.run(command, capture_output=True, text=True, timeout=60)


def inputs_of(case):
    return case.get("inputs", [case.get("input")])


class SiteDeclarations(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix="openwaf-007-site-"))

    def tearDown(self):
        for path in self.folder.glob("*"):
            path.unlink()
        self.folder.rmdir()

    def test_each_accepted_input_yields_the_canonical_site(self):
        for case in (c for c in CASES if c["result"] == "accepted"):
            with self.subTest(case=case["id"]):
                out = self.folder / f"{case['id']}.json"
                done = site(inputs_of(case), out)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertEqual(json.loads(out.read_text()), EXPECTED)

    def test_environment_and_yaml_sources_agree_exactly(self):
        env = site(["examples/site-env-valid.env"])
        yaml = site(["examples/site-yaml-valid.yaml"])
        self.assertEqual(env.returncode, 0, env.stdout + env.stderr)
        self.assertEqual(yaml.returncode, 0, yaml.stdout + yaml.stderr)
        self.assertEqual(json.loads(env.stdout), json.loads(yaml.stdout))

    def test_an_existing_output_file_is_never_overwritten(self):
        out = self.folder / "operator-site.json"
        out.write_text("operator content")
        done = site(["examples/site-env-valid.env"], out)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(json.loads(done.stdout)["code"], "EXISTING_OUTPUT")
        self.assertEqual(out.read_text(), "operator content", "an operator file was overwritten")

    def test_each_refused_input_names_its_code_and_field_and_writes_nothing(self):
        for case in (c for c in CASES if c["result"] == "refused"):
            with self.subTest(case=case["id"]):
                out = self.folder / f"{case['id']}.json"
                done = site(inputs_of(case), out)
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                refusal = json.loads(done.stdout)
                self.assertEqual(refusal["result"], "refused")
                self.assertEqual(refusal["code"], case["code"])
                self.assertEqual(refusal["field"], case["field"])
                self.assertFalse(out.exists(), "a refused input wrote a file")


    def test_an_accepted_input_name_set_is_exactly_the_reviewed_one(self):
        # review.md H-15 (accepted 2026-12-23): these are the only environment input names.
        reviewed = {"OPENWAF_HOSTNAME", "OPENWAF_ORIGIN", "OPENWAF_ORIGIN_NAME", "OPENWAF_TRUST_REF",
                    "OPENWAF_TLS", "OPENWAF_PROFILE", "OPENWAF_BODY_BYTES",
                    "OPENWAF_CONNECT_SECONDS", "OPENWAF_READ_SECONDS"}
        probe = ("import sys; sys.path.insert(0, sys.argv[1]); import openwaf_docker as d; "
                 "print(' '.join(sorted(d.ENV_KEYS)))")
        done = subprocess.run([sys.executable, "-I", "-c", probe, str(TOOL.parent)],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(set(done.stdout.split()), reviewed)

    def test_a_crash_exits_2_and_is_never_reported_as_a_refusal(self):
        # An input the code does not anticipate (a YAML integer where text is required) raises an
        # uncaught exception. Review H-15: a crash exits 2, the code for "could not run".
        crash = self.folder / "crash.yaml"
        crash.write_text("sites:\n  - hostname: 12345\n    origin: https://app.internal.example:8443\n"
                         "    originName: app.internal.example\n    trustRef: secret:trust/origin-ca\n"
                         "    certificateRef: secret:tls/site-cert\n    profile: standard\n"
                         "    limits: {bodyBytes: 1, connectSeconds: 1, readSeconds: 1}\n")
        done = subprocess.run([sys.executable, "-I", str(TOOL), "site", "--input", str(crash)],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertNotIn('"refused"', done.stdout, "a crash was reported as a refusal")
        self.assertIn("could not run", done.stderr)


if __name__ == "__main__":
    unittest.main()
