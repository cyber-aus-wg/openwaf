"""FR-009-04 / CON-04: read real `docker save` archives (containerd image store).

The containerd image store writes an OCI image layout: `oci-layout`, `index.json`
and `blobs/sha256/<hex>`, with an optional legacy `manifest.json`. Archives are
built here at test time from synthetic layers. Anything that cannot be read,
verified or parsed is 'uninspectable' and fails closed. Nothing secret is
committed.
"""
import gzip
import hashlib
import json
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/consolidation"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import layers  # noqa: E402
from test_layers import CLEAN_BASE, make_elf, make_tar  # noqa: E402

OCI_LAYER = "application/vnd.oci.image.layer.v1.tar+gzip"
OCI_MANIFEST = "application/vnd.oci.image.manifest.v1+json"
OCI_INDEX = "application/vnd.oci.image.index.v1+json"


def sha(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def blob_name(digest):
    return "blobs/sha256/" + digest.split(":", 1)[1]


def gz(data):
    return gzip.compress(data)


def build_archive(files):
    """Write a tar of name -> bytes and return its bytes."""
    return make_tar([(name, "file", data) for name, data in files.items()])


def oci_files(layer_blobs, config=None, *, attestation=True, flat=False, media=OCI_LAYER):
    """Return (files, image_id) for an OCI layout shaped like containerd's output."""
    if config is None:
        config = {"architecture": "amd64", "os": "linux",
                  "config": {"User": "65532", "Entrypoint": ["/bin/app"], "Env": ["PATH=/bin"]}}
    files = {}
    config_bytes = json.dumps(config).encode()
    config_digest = sha(config_bytes)
    files[blob_name(config_digest)] = config_bytes
    layer_descs = []
    for blob in layer_blobs:
        digest = sha(blob)
        files[blob_name(digest)] = blob
        layer_descs.append({"mediaType": media, "digest": digest, "size": len(blob)})
    manifest = {"schemaVersion": 2, "mediaType": OCI_MANIFEST,
                "config": {"mediaType": "application/vnd.oci.image.config.v1+json",
                           "digest": config_digest, "size": len(config_bytes)},
                "layers": layer_descs}
    manifest_bytes = json.dumps(manifest).encode()
    manifest_digest = sha(manifest_bytes)
    files[blob_name(manifest_digest)] = manifest_bytes
    entries = [{"mediaType": OCI_MANIFEST, "digest": manifest_digest, "size": len(manifest_bytes),
                "platform": {"architecture": "amd64", "os": "linux"}}]
    if attestation:
        provenance = json.dumps({"_type": "https://in-toto.io/Statement/v1",
                                 "predicateType": "https://slsa.dev/provenance/v1"}).encode()
        provenance_digest = sha(provenance)
        files[blob_name(provenance_digest)] = provenance
        empty = b"{}"
        files[blob_name(sha(empty))] = empty
        attestation_doc = {"schemaVersion": 2, "mediaType": OCI_MANIFEST,
                           "artifactType": "application/vnd.docker.attestation.manifest.v1+json",
                           "config": {"mediaType": "application/vnd.oci.empty.v1+json",
                                      "digest": sha(empty), "size": len(empty)},
                           "layers": [{"mediaType": "application/vnd.in-toto+json",
                                       "digest": provenance_digest, "size": len(provenance)}]}
        attestation_bytes = json.dumps(attestation_doc).encode()
        attestation_digest = sha(attestation_bytes)
        files[blob_name(attestation_digest)] = attestation_bytes
        entries.append({"mediaType": OCI_MANIFEST, "digest": attestation_digest,
                        "size": len(attestation_bytes),
                        "annotations": {"vnd.docker.reference.type": "attestation-manifest"},
                        "platform": {"architecture": "unknown", "os": "unknown"}})
    if flat:
        top = {"schemaVersion": 2, "mediaType": OCI_INDEX, "manifests": entries}
        image_id = manifest_digest
    else:
        inner = json.dumps({"schemaVersion": 2, "mediaType": OCI_INDEX, "manifests": entries}).encode()
        inner_digest = sha(inner)
        files[blob_name(inner_digest)] = inner
        top = {"schemaVersion": 2, "mediaType": OCI_INDEX,
               "manifests": [{"mediaType": OCI_INDEX, "digest": inner_digest, "size": len(inner),
                              "annotations": {"io.containerd.image.name": "docker.io/openwaf/test:local"}}]}
        image_id = inner_digest
    files["index.json"] = json.dumps(top).encode()
    files["oci-layout"] = b'{"imageLayoutVersion":"1.0.0"}'
    return files, image_id


def clean_layers():
    top = make_tar([("usr/share/doc/notice.txt", "file", b"Licence notice for the synthetic runtime.\n")])
    return [gz(make_tar(CLEAN_BASE)), gz(top)]


class ArchiveTests(unittest.TestCase):

    def inspect(self, data):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "image.tar"
            path.write_bytes(data)
            return layers.inspect_archive(path)

    def inspect_files(self, files):
        return self.inspect(build_archive(files))

    def test_clean_archive_is_admitted_with_image_id_and_runtime_view(self):
        files, image_id = oci_files(clean_layers())
        report = self.inspect_files(files)
        self.assertEqual(report["status"], "admitted", report)
        self.assertEqual(report["imageId"], [image_id])
        self.assertEqual(report["platforms"], ["linux/amd64"])
        self.assertEqual(report["findings"], [])
        self.assertEqual(report["uninspectable"], [])
        self.assertEqual(report["runtimeFileCount"], {"linux/amd64": 3})

    def test_attestation_manifest_is_skipped_with_a_reason_and_not_inspected_as_runtime(self):
        files, _ = oci_files(clean_layers(), attestation=True)
        report = self.inspect_files(files)
        self.assertEqual(report["status"], "admitted", report)
        self.assertEqual(len(report["skipped"]), 1)
        self.assertIn("attestation", report["skipped"][0]["reason"])

    def test_flat_index_listing_the_manifest_directly_is_admitted(self):
        files, image_id = oci_files(clean_layers(), attestation=False, flat=True)
        report = self.inspect_files(files)
        self.assertEqual(report["status"], "admitted", report)
        self.assertEqual(report["imageId"], [image_id])

    def test_inert_source_in_a_layer_is_reported_with_its_layer_digest(self):
        source = b"using System;\nnamespace Synthetic.Tools {\n  public class Probe { }\n}\n"
        blobs = clean_layers() + [gz(make_tar([("usr/share/doc/notes.dat", "file", source)]))]
        files, _ = oci_files(blobs)
        report = self.inspect_files(files)
        self.assertEqual(report["status"], "refused")
        matches = [f for f in report["findings"] if f["path"] == "usr/share/doc/notes.dat"
                   and f["category"] == "source"]
        self.assertEqual(len(matches), 1, report["findings"])
        self.assertEqual(matches[0]["layerDigest"], sha(blobs[2]))
        self.assertEqual(matches[0]["platform"], "linux/amd64")

    def test_sdk_in_a_deleted_lower_layer_is_still_reported_at_its_own_layer(self):
        lower = gz(make_tar(CLEAN_BASE + [("usr/share/dotnet/sdk/8.0.100/dotnet.dll", "file", b"MZ-synthetic")]))
        upper = gz(make_tar([("usr/share/dotnet/.wh.sdk", "file", b"")]))
        files, _ = oci_files([lower, upper])
        report = self.inspect_files(files)
        self.assertEqual(report["status"], "refused")
        matches = [f for f in report["findings"] if f["category"] == "sdk"]
        self.assertEqual(len(matches), 1, report["findings"])
        self.assertEqual(matches[0]["layerDigest"], sha(lower))

    def test_key_debug_symbol_source_map_and_nested_archive_are_each_reported(self):
        key = b"-----BEGIN PRIVATE KEY-----\nAAAA\n-----END PRIVATE KEY-----\n"
        source_map = json.dumps({"version": 3, "sources": ["a.ts"], "mappings": "AAAA"}).encode()
        inner = gz(make_tar([("plugin/readme", "file", b"x")]))
        blobs = clean_layers() + [gz(make_tar([
            ("etc/test.pem", "file", key),
            ("bin/app.dbg", "file", make_elf([".text", ".debug_info"])),
            ("assets/map.json", "file", source_map),
            ("usr/share/app/plugins.bin", "file", inner),
        ]))]
        files, _ = oci_files(blobs)
        report = self.inspect_files(files)
        self.assertEqual(report["status"], "refused")
        found = {(f["path"], f["category"]) for f in report["findings"]}
        self.assertTrue({("etc/test.pem", "key material"), ("bin/app.dbg", "debug symbol"),
                         ("assets/map.json", "source map"),
                         ("usr/share/app/plugins.bin", "nested archive")} <= found, found)
        self.assertTrue(all(f["layerDigest"] == sha(blobs[2]) for f in report["findings"]))

    def test_missing_index_json_is_uninspectable(self):
        files, _ = oci_files(clean_layers())
        del files["index.json"]
        report = self.inspect_files(files)
        self.assertEqual(report["status"], "uninspectable")

    def test_archive_that_is_not_a_tar_is_uninspectable(self):
        report = self.inspect(b"this is not a docker save archive")
        self.assertEqual(report["status"], "uninspectable")

    def test_truncated_archive_is_uninspectable(self):
        files, _ = oci_files(clean_layers())
        data = build_archive(files)
        report = self.inspect(data[: len(data) // 2])
        self.assertEqual(report["status"], "uninspectable")

    def test_missing_layer_blob_is_uninspectable_and_names_the_layer(self):
        blobs = clean_layers()
        files, _ = oci_files(blobs)
        del files[blob_name(sha(blobs[1]))]
        report = self.inspect_files(files)
        self.assertEqual(report["status"], "uninspectable")
        self.assertTrue(any(sha(blobs[1]) in item for item in report["uninspectable"]), report)

    def test_blob_whose_bytes_do_not_match_its_digest_is_uninspectable(self):
        blobs = clean_layers()
        files, _ = oci_files(blobs)
        files[blob_name(sha(blobs[0]))] = gz(make_tar([("bin/swapped", "file", b"swapped")]))
        report = self.inspect_files(files)
        self.assertEqual(report["status"], "uninspectable")
        self.assertTrue(any("digest" in item for item in report["uninspectable"]), report)

    def test_config_blob_that_is_not_json_is_uninspectable(self):
        files, _ = oci_files(clean_layers())
        config_name = [n for n in files if n.startswith("blobs/") and b'"config"' in files[n]][0]
        files[config_name] = b"\x00\x01 not json"
        report = self.inspect_files(files)
        self.assertEqual(report["status"], "uninspectable")

    def test_unsupported_layer_media_type_such_as_zstd_is_uninspectable(self):
        files, _ = oci_files(clean_layers(), media="application/vnd.oci.image.layer.v1.tar+zstd")
        report = self.inspect_files(files)
        self.assertEqual(report["status"], "uninspectable")
        self.assertTrue(any("zstd" in item for item in report["uninspectable"]), report)

    def test_legacy_manifest_json_that_disagrees_with_the_index_is_uninspectable(self):
        blobs = clean_layers()
        files, _ = oci_files(blobs)
        legacy = [{"Config": "blobs/sha256/" + "0" * 64, "RepoTags": ["openwaf/x:local"],
                   "Layers": [blob_name(sha(blobs[0]))]}]
        files["manifest.json"] = json.dumps(legacy).encode()
        report = self.inspect_files(files)
        self.assertEqual(report["status"], "uninspectable")

    def test_runtime_config_that_declares_a_source_volume_is_refused(self):
        config = {"architecture": "amd64", "os": "linux",
                  "config": {"Volumes": {"/src": {}}, "Entrypoint": ["/bin/app"]}}
        files, _ = oci_files(clean_layers(), config=config)
        report = self.inspect_files(files)
        self.assertEqual(report["status"], "refused")
        self.assertTrue(any(f["category"] == "runtime configuration" for f in report["findings"]),
                        report["findings"])

    def test_archive_with_only_an_attestation_has_no_runtime_image_and_fails_closed(self):
        files, _ = oci_files(clean_layers())
        top = json.loads(files["index.json"])
        inner = json.loads(files[blob_name(top["manifests"][0]["digest"])])
        inner["manifests"] = [m for m in inner["manifests"] if "annotations" in m]
        inner_bytes = json.dumps(inner).encode()
        files[blob_name(sha(inner_bytes))] = inner_bytes
        top["manifests"][0]["digest"] = sha(inner_bytes)
        top["manifests"][0]["size"] = len(inner_bytes)
        files["index.json"] = json.dumps(top).encode()
        report = self.inspect_files(files)
        self.assertEqual(report["status"], "uninspectable")

    def test_command_line_exit_status_follows_admission(self):
        clean_files, _ = oci_files(clean_layers())
        dirty_files, _ = oci_files(clean_layers() + [gz(make_tar([("app/src/Program.cs", "file", b"using System;\n")]))])
        with tempfile.TemporaryDirectory() as directory:
            clean = Path(directory) / "clean.tar"
            dirty = Path(directory) / "dirty.tar"
            clean.write_bytes(build_archive(clean_files))
            dirty.write_bytes(build_archive(dirty_files))
            self.assertEqual(layers.main([str(clean)]), 0)
            self.assertEqual(layers.main([str(dirty)]), 1)


if __name__ == "__main__":
    unittest.main()
