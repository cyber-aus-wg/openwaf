"""Stand-in for the 001 host operation. State lives on disk so it survives a kill."""
import json
import os
from pathlib import Path


class Host:
    def __init__(self, folder, broken=()):
        self.path, self.broken = Path(folder) / "host.json", set(broken)

    def read(self):
        return json.loads(self.path.read_text())

    def write(self, **changes):
        state = {**(self.read() if self.path.exists() else {}), **changes}
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(state))
        os.replace(temporary, self.path)

    def isolate(self):
        self.write(admitted=False)

    def apply(self, manifest):
        assert not self.read()["admitted"], "changed while serving"
        self.write(running={c["id"]: c["digest"] for c in manifest["components"]}, release=manifest["release"],
                   schema=manifest["sequence"])

    def apply_revocations(self, revocations):
        self.write(revoked=sorted(revocations["revoked"]))

    def observe(self):
        return self.read()["running"]

    def check(self):
        """Legitimate write accepted and test write denied."""
        return self.read()["release"] not in self.broken

    def admit(self):
        self.write(admitted=True)
