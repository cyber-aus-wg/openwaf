"""Independent observation of disposable control fixtures (T004).

Images, one internal network, a synthetic counting origin and a disposable gateway, all named
for one run and removed by close(). Observations come from docker inspect, the saved layer
bytes (tools/consolidation/layers.py) and the origin's write log.
"""
import base64
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAYERS = ROOT / "tools" / "consolidation" / "layers.py"
ORIGIN_IMAGE = "python:3.14-slim"

ORIGIN = """
import http.server as h
class H(h.BaseHTTPRequestHandler):
    def do_POST(s):
        body = s.rfile.read(int(s.headers.get('content-length', 0)))
        with open('/tmp/receipts', 'ab') as log:
            log.write(body + b'\\n')
        s.send_response(200); s.send_header('content-length', '0'); s.end_headers()
h.ThreadingHTTPServer(('0.0.0.0', 8000), H).serve_forever()
"""

CLIENT = """
import base64, sys, urllib.error, urllib.request
request = urllib.request.Request(sys.argv[1] + '/write', data=base64.b64decode(sys.argv[2]),
    headers={'Host': 'app.example.test', 'User-Agent': 'openwaf-test', 'Accept': '*/*'})
try:
    print(urllib.request.urlopen(request, timeout=10).status)
except urllib.error.HTTPError as error:
    print(error.code)
"""


def docker(*args):
    done = subprocess.run(["docker", *map(str, args)], capture_output=True, text=True, timeout=180)
    if done.returncode != 0:
        raise RuntimeError(f"docker {args[0]} failed: {done.stderr.strip()[-400:]}")
    return done.stdout.strip()


class Rig:
    def __init__(self, run_id):
        self.run_id = run_id
        self.tags, self.containers, self.networks = [], [], []

    def _network(self, suffix, *options):
        name = f"{self.run_id}-{suffix}"
        docker("network", "create", *options, name)
        self.networks.append(name)
        return name

    def _run(self, suffix, *args):
        name = f"{self.run_id}-{suffix}"
        self.containers.append(name)
        docker("run", "-d", "--name", name, *args)
        return name

    def build(self, context, tag):
        """Build one disposable image with no network. Returns its image ID."""
        reference = f"{self.run_id}:{tag}"
        self.tags.append(reference)
        with tempfile.TemporaryDirectory() as folder:
            iidfile = Path(folder) / "iid"
            docker("build", "--network", "none", "--provenance=false", "--iidfile", iidfile,
                   "-t", reference, context)
            return iidfile.read_text().strip()

    def start(self, gateway_image):
        network = self._network("internal", "--internal")
        self.origin = self._run("origin", "--network", network, "--network-alias", "origin",
                                "--user", "65532:65532", ORIGIN_IMAGE, "python3", "-c", ORIGIN)
        self.gateway = self._run("gateway", "--network", network, "--network-alias", "gateway",
                                 "-e", "BACKEND=http://origin:8000", gateway_image)
        deadline = time.monotonic() + 60
        while True:
            try:
                # A GET is not logged by the origin, so readiness adds no receipt.
                docker("exec", self.origin, "python3", "-c",
                       "import socket; [socket.create_connection((h, p), 2) for h, p in "
                       "(('gateway', 8080), ('127.0.0.1', 8000))]")
                return
            except RuntimeError:
                if time.monotonic() > deadline:
                    raise
                time.sleep(0.5)

    def write(self, body, target="http://gateway:8080"):
        encoded = base64.b64encode(body).decode()
        return int(docker("exec", self.origin, "python3", "-c", CLIENT, target, encoded))

    def receipts(self, body):
        log = docker("exec", self.origin, "sh", "-c", "cat /tmp/receipts 2>/dev/null || true")
        return log.splitlines().count(body.decode())

    def publish_extra_listener(self, image):
        """A deliberately wrong state: a container that publishes a port, on loopback only."""
        network = self._network("edge")
        return self._run("listener", "--network", network, "-p", "127.0.0.1::8080",
                         "-e", "BACKEND=http://127.0.0.1:9", image)

    def remove(self, name):
        docker("rm", "-f", name)
        self.containers.remove(name)

    def _image(self, name, reference):
        inspect = json.loads(docker("image", "inspect", reference))[0]
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / "image.tar"
            docker("save", "-o", archive, reference)
            done = subprocess.run([sys.executable, "-I", "-B", str(LAYERS), str(archive)],
                                  capture_output=True, text=True, timeout=180)
        report = json.loads(done.stdout)
        if report["status"] not in ("admitted", "refused"):
            raise RuntimeError(f"{reference}: layers were not inspectable")
        return {"name": name, "role": (inspect["Config"].get("Labels") or {}).get("org.openwaf.test.role"),
                "digest": inspect["Id"], "platform": f"{inspect['Os']}/{inspect['Architecture']}",
                "layers": inspect["RootFS"]["Layers"],
                "prohibited": sorted({finding["path"] for finding in report["findings"]})}

    def observe(self, images, denied_body):
        listeners = []
        for name in self.containers:
            ports = json.loads(docker("inspect", name, "--format", "{{json .NetworkSettings.Ports}}"))
            listeners += [f"{binding['HostIp']}:{port}" for port, bindings in (ports or {}).items()
                          for binding in bindings or []]
        return {"source": "inspect",
                "images": [self._image(name, ref) for name, ref in images.items()],
                "listeners": listeners, "deniedWriteOriginReceipts": self.receipts(denied_body)}

    def close(self):
        for command, names in ((("rm", "-f"), self.containers), (("network", "rm"), self.networks),
                               (("image", "rm", "-f"), self.tags)):
            for name in names:
                subprocess.run(["docker", *command, name], capture_output=True, timeout=180)
