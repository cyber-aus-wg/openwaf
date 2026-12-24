"""FR-009-04 / CON-04: inspect actual layer bytes, not names or the merged view.

Layers are built at test time as in-memory tar archives. Every seeded defect is
generated in its own image, so each finding is attributable to one input. Fake
key material and ELF bytes are generated at test time. Nothing secret is
committed.
"""
import base64
import gzip
import io
import json
import os
import struct
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/consolidation"))

import layers  # noqa: E402


def make_tar(entries):
    """entries: (path, kind, payload) with kind in file, dir, symlink."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as archive:
        for path, kind, payload in entries:
            info = tarfile.TarInfo(path)
            if kind == "dir":
                info.type = tarfile.DIRTYPE
                info.mode = 0o755
                archive.addfile(info)
            elif kind == "symlink":
                info.type = tarfile.SYMTYPE
                info.linkname = payload
                archive.addfile(info)
            else:
                info.size = len(payload)
                info.mode = 0o755
                archive.addfile(info, io.BytesIO(payload))
    return buffer.getvalue()


def make_elf(section_names):
    """A minimal ELF64 little-endian file whose section names are given."""
    sections = [""] + section_names + [".shstrtab"]
    strtab = b"\0"
    offsets = {}
    for name in sections[1:]:
        offsets[name] = len(strtab)
        strtab += name.encode() + b"\0"
    shoff = 64 + len(strtab)
    header = bytearray(64)
    header[0:4] = b"\x7fELF"
    header[4], header[5], header[6] = 2, 1, 1
    struct.pack_into("<HHIQQQIHHHHHH", header, 0x10, 2, 62, 1, 0, 0, shoff, 0, 64, 0, 0, 64,
                     len(sections), len(sections) - 1)
    table = bytearray()
    for index, name in enumerate(sections):
        if index == 0:
            table += bytes(64)
        elif name == ".shstrtab":
            table += struct.pack("<IIQQQQIIQQ", offsets[name], 3, 0, 0, 64, len(strtab), 0, 0, 1, 0)
        else:
            table += struct.pack("<IIQQQQIIQQ", offsets[name], 1, 0, 0, 0, 0, 0, 0, 1, 0)
    return bytes(header) + strtab + bytes(table)


def fake_pem():
    """Test-time key material: random bytes in PEM armour, not a usable key."""
    body = base64.encodebytes(os.urandom(48)).decode()
    return f"-----BEGIN PRIVATE KEY-----\n{body}-----END PRIVATE KEY-----\n".encode()


CLEAN_BASE = [
    ("bin/", "dir", b""),
    ("bin/app", "file", make_elf([".text", ".rodata"])),
    ("etc/config.json", "file", b'{"synthetic": true}\n'),
]


class LayerTests(unittest.TestCase):

    def findings_of(self, *layer_entries):
        return layers.inspect_layers([make_tar(entries) for entries in layer_entries])

    def assert_one_finding(self, findings, layer, path, category):
        matches = [f for f in findings if f["layer"] == layer and f["path"] == path
                   and f["category"] == category]
        self.assertEqual(len(matches), 1,
                         f"expected finding {category} at layer {layer} {path}; got {findings}")

    def test_clean_image_has_no_findings_and_a_runtime_only_merged_view(self):
        base = CLEAN_BASE
        top = [("usr/share/doc/notice.txt", "file", b"Licence notice for the synthetic runtime.\n")]
        self.assertEqual(self.findings_of(base, top), [])
        merged = layers.merged_view([make_tar(base), make_tar(top)])
        self.assertEqual(merged, {"bin/app", "etc/config.json", "usr/share/doc/notice.txt"})
        self.assertEqual(layers.admit_image([make_tar(base), make_tar(top)]), sorted(merged))

    def test_inert_source_under_an_unrelated_extension_is_detected(self):
        source = b"using System;\nnamespace Synthetic.Tools {\n  public class Probe { }\n}\n"
        findings = self.findings_of(CLEAN_BASE, [("usr/share/doc/notes.dat", "file", source)])
        self.assert_one_finding(findings, 1, "usr/share/doc/notes.dat", "source")

    def test_sdk_in_a_deleted_lower_layer_is_detected_at_its_own_layer(self):
        lower = CLEAN_BASE + [("usr/share/dotnet/sdk/8.0.100/dotnet.dll", "file", b"MZ-synthetic")]
        upper = [("usr/share/dotnet/.wh.sdk", "file", b"")]
        findings = self.findings_of(lower, upper)
        self.assert_one_finding(findings, 0, "usr/share/dotnet/sdk/8.0.100/dotnet.dll", "sdk")
        self.assertNotIn("usr/share/dotnet/sdk/8.0.100/dotnet.dll",
                         layers.merged_view([make_tar(lower), make_tar(upper)]))

    def test_source_map_is_detected_by_content_not_name(self):
        source_map = json.dumps({"version": 3, "sources": ["../src/main.ts"],
                                 "mappings": "AAAA", "sourcesContent": ["export {}"]}).encode()
        findings = self.findings_of(CLEAN_BASE, [("assets/bundle.json", "file", source_map)])
        self.assert_one_finding(findings, 1, "assets/bundle.json", "source map")

    def test_test_key_material_is_detected(self):
        findings = self.findings_of(CLEAN_BASE, [("etc/openwaf/test-signing.pem", "file", fake_pem())])
        self.assert_one_finding(findings, 1, "etc/openwaf/test-signing.pem", "key material")

    def test_debug_symbol_section_is_detected(self):
        with_debug = make_elf([".text", ".debug_info"])
        findings = self.findings_of([("bin/app", "file", with_debug)])
        self.assert_one_finding(findings, 0, "bin/app", "debug symbol")

    def test_clean_elf_without_debug_sections_is_not_flagged(self):
        self.assertEqual(self.findings_of([("bin/app", "file", make_elf([".text"]))]), [])

    def test_opaque_nested_archive_is_detected(self):
        inner = gzip.compress(make_tar([("plugin/readme", "file", b"x")]))
        findings = self.findings_of(CLEAN_BASE, [("usr/share/app/plugins.bin", "file", inner)])
        self.assert_one_finding(findings, 1, "usr/share/app/plugins.bin", "nested archive")

    def test_corrupt_gzip_layer_is_uninspectable_and_fails_closed(self):
        broken = b"\x1f\x8b" + os.urandom(64)
        findings = layers.inspect_layers([make_tar(CLEAN_BASE), broken])
        self.assert_one_finding(findings, 1, "", "uninspectable")
        with self.assertRaises(layers.LayerRejected):
            layers.admit_image([make_tar(CLEAN_BASE), broken])

    def test_non_archive_layer_is_uninspectable_and_fails_closed(self):
        findings = layers.inspect_layers([b"not an archive at all"])
        self.assert_one_finding(findings, 0, "", "uninspectable")

    def test_headers_under_usr_local_include_are_detected(self):
        findings = self.findings_of(CLEAN_BASE, [("usr/local/include/synthetic/abi.dat", "file", b"x")])
        self.assert_one_finding(findings, 1, "usr/local/include/synthetic/abi.dat", "development headers")

    def test_admission_refuses_any_finding(self):
        dirty = [("usr/share/doc/notes.dat", "file", b"#include <stdio.h>\nint main(void){return 0;}\n")]
        with self.assertRaises(layers.LayerRejected):
            layers.admit_image([make_tar(CLEAN_BASE), make_tar(dirty)])

    def test_runtime_config_that_mounts_source_is_refused(self):
        with self.assertRaises(layers.LayerRejected):
            layers.check_runtime_config({"Config": {"Volumes": {"/src": {}}, "Env": []}})

    def test_dot_slash_whiteout_still_removes_its_lower_layer_file(self):
        lower = [("./usr/share/dotnet/sdk/x.dll", "file", b"MZ-synthetic")]
        upper = [("./usr/share/dotnet/.wh.sdk", "file", b"")]
        merged = layers.merged_view([make_tar(lower), make_tar(upper)])
        self.assertNotIn("usr/share/dotnet/sdk/x.dll", merged)

    def test_defective_layer_is_quarantined_with_a_report(self):
        dirty = make_tar([("usr/share/dotnet/sdk/8.0.100/dotnet.dll", "file", b"MZ-synthetic")])
        findings = layers.inspect_layers([make_tar(CLEAN_BASE), dirty])
        with tempfile.TemporaryDirectory() as directory:
            quarantine_dir = Path(directory)
            layers.quarantine(findings, [make_tar(CLEAN_BASE), dirty], quarantine_dir)
            quarantined = sorted(p.name for p in quarantine_dir.iterdir())
            self.assertIn("layer-1.tar", quarantined)
            self.assertIn("report.json", quarantined)
            self.assertEqual((quarantine_dir / "layer-1.tar").read_bytes(), dirty)
            report = json.loads((quarantine_dir / "report.json").read_text())
            self.assertTrue(any(item["category"] == "sdk" for item in report["findings"]))


if __name__ == "__main__":
    unittest.main()
