"""009 T005 / T006 · FR-009-01 · CON-01 against real image identities.

Builds three inert synthetic images from local bases only (FROM scratch and the
base tag built here; nothing is pulled), with the tag prefix openwaf-009-inv,
then removes them. The approval is derived independently from `docker save`
(config blob hashed and read as the image config), and the observation comes
from the tool's read-only `docker image inspect`. The two paths must agree.

Docker is required. A missing or failing Docker is an error, never a skip.

Run: python3 -m unittest -v tests/consolidation/inventory/test_images.py
"""
import hashlib
import importlib.util
import json
import subprocess
import tarfile
import tempfile
import unittest
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCKER_DIR = HERE / "docker"
TOOL = Path(__file__).resolve().parents[3] / "tools/consolidation/inventory.py"
PREFIX = "openwaf-009-inv"
# One tag set per process: concurrent runs on the shared daemon must not move each other's tags.
RUN_ID = uuid.uuid4().hex[:10]
BASE = f"{PREFIX}-{RUN_ID}-base:t1"
FULL = f"{PREFIX}-{RUN_ID}-full:t1"
OMITTED = f"{PREFIX}-{RUN_ID}-omitted:t1"


def load_tool():
    spec = importlib.util.spec_from_file_location("openwaf_consolidation_inventory", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


inv = load_tool()


def docker(*args, timeout=600):
    result = subprocess.run(["docker", *args], capture_output=True, text=True, timeout=timeout)
    if result.returncode != 0:
        raise RuntimeError(f"docker {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def blob(tar, digest):
    """Return a blob's bytes after checking that its content matches its digest."""
    data = tar.extractfile("blobs/" + digest.replace(":", "/")).read()
    if "sha256:" + hashlib.sha256(data).hexdigest() != digest:
        raise AssertionError(f"archive blob {digest} does not match its own digest")
    return data


def independent_identity(reference):
    """Read the image through `docker save`, not `docker image inspect`.

    The OCI index digest (containerd image store) and the config digest (classic
    store) are both derived here. The one the archive's top-level index names is
    the identity docker reports as the image ID on this daemon; the test checks
    that the tool reports exactly that digest.
    """
    with tempfile.TemporaryDirectory() as scratch:
        archive = Path(scratch) / "image.tar"
        docker("save", reference, "-o", str(archive))
        with tarfile.open(archive) as tar:
            index = json.loads(tar.extractfile("index.json").read())
            top = index["manifests"][0]["digest"]
            top_bytes = blob(tar, top)
            # Walk to the platform manifest when the top entry is an index.
            document = json.loads(top_bytes)
            if "manifests" in document:
                platform_entry = document["manifests"][0]
                manifest = json.loads(blob(tar, platform_entry["digest"]))
            else:
                manifest = document
            config_bytes = blob(tar, manifest["config"]["digest"])
    config = json.loads(config_bytes)
    containerd_store = "manifests" in json.loads(top_bytes)
    return {
        "digest": top if containerd_store else manifest["config"]["digest"],
        "platform": f"{config['os']}/{config['architecture']}",
        "layers": config["rootfs"]["diff_ids"],
    }


def approved_document(identity):
    """An approval for the full image, built from the independent identity only."""
    base_digest, policy_digest = identity["layers"][0], identity["layers"][1]
    common = {
        "origin": "Synthetic build from tests/consolidation/inventory/docker",
        "licence": "MIT",
        "version": "1.0.0-test",
        "support": {"status": "supported", "until": "2099-12-31"},
        "owner": "Synthetic test owner",
    }
    return {
        "schema": "openwaf.inventory/1",
        "approval": {
            "approvedBy": "Synthetic approver",
            "approvedAt": "2026-12-23T00:00:00Z",
            "reference": "SYNTH-009-INV-IMAGES",
        },
        "entries": [
            dict(common, id="base-layer", kind="layer", platform=identity["platform"],
                 digest=base_digest, purpose="Synthetic inherited base layer"),
            dict(common, id="policy-layer", kind="layer", platform=identity["platform"],
                 digest=policy_digest, purpose="Synthetic policy layer"),
            dict(common, id="gateway-image", kind="image", platform=identity["platform"],
                 digest=identity["digest"], purpose="Synthetic gateway image",
                 layers=["base-layer", "policy-layer"]),
        ],
    }


def problems_for(problems, entry_id):
    return [item for item in problems if item.get("entry") == entry_id]


class RealImageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            docker("version", "--format", "{{.Server.Version}}")
            docker("build", "--pull=false", "-t", BASE, "-f", str(DOCKER_DIR / "Dockerfile.base"),
                   str(DOCKER_DIR))
            docker("build", "--pull=false", "--build-arg", f"BASE_REFERENCE={BASE}", "-t", FULL,
                   "-f", str(DOCKER_DIR / "Dockerfile.full"), str(DOCKER_DIR))
            docker("build", "--pull=false", "-t", OMITTED, "-f",
                   str(DOCKER_DIR / "Dockerfile.omitted"), str(DOCKER_DIR))
        except Exception:
            cls.tearDownClass()
            raise

    @classmethod
    def tearDownClass(cls):
        for reference in [FULL, OMITTED, BASE]:
            subprocess.run(["docker", "image", "rm", "-f", reference],
                           capture_output=True, text=True)

    def test_real_full_image_matches_independent_approval(self):
        identity = independent_identity(FULL)
        document = approved_document(identity)
        self.assertEqual(inv.validate_inventory(document), [])
        observed = inv.observe_image(FULL)
        self.assertEqual(observed.get("digest"), identity["digest"],
                         "tool must observe the same image digest as docker save")
        self.assertEqual(observed.get("platform"), identity["platform"])
        self.assertEqual(observed.get("layers"), identity["layers"],
                         "tool must observe the same layers, in order, as the config")
        self.assertEqual(inv.compare_inventories(document, {"gateway-image": observed}), [])

    def test_omitted_base_layer_in_real_image_is_named(self):
        identity = independent_identity(FULL)
        document = approved_document(identity)
        observed = inv.observe_image(OMITTED)
        problems = inv.compare_inventories(document, {"gateway-image": observed})
        named = problems_for(problems, "base-layer")
        self.assertTrue(named, f"omitted base layer must be named, got {problems!r}")
        self.assertEqual(named[0].get("problem"), "omitted")


if __name__ == "__main__":
    unittest.main()
