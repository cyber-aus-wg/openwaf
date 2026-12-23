#!/usr/bin/env python3
"""Install the execution policy and the signed trust list on the host, as root.

    apply.py MANIFEST SIGNATURE PUBLIC_KEY observe|enforce

The manifest is verified before anything on the host changes. `observe` logs
what would be denied; use it on a replica before `enforce`.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import manifest  # noqa: E402

ETC = Path("/etc/fapolicyd")


def apply(document_path, signature_path, public_key, mode):
    if mode not in ("observe", "enforce"):
        raise manifest.Refused("mode must be observe or enforce")
    document = json.loads(Path(document_path).read_text())
    lines = manifest.trust_lines(document, Path(signature_path).read_text(), public_key)
    (ETC / "rules.d").mkdir(exist_ok=True)
    shutil.copyfile(Path(__file__).resolve().parents[2] / "debian/fapolicyd/openwaf.rules", ETC / "rules.d/90-openwaf.rules")
    (ETC / "trust.d/openwaf").write_text("".join(f"{line}\n" for line in lines))
    conf = (ETC / "fapolicyd.conf").read_text()
    for key, value in (("permissive", int(mode == "observe")), ("trust", "debdb,file"), ("integrity", "sha256")):
        conf, count = re.subn(rf"(?m)^{key}\s*=.*$", f"{key} = {value}", conf)
        if count != 1:
            raise manifest.Refused(f"fapolicyd.conf has no single '{key}' setting")
    (ETC / "fapolicyd.conf").write_text(conf)
    subprocess.run(["systemctl", "enable", "--now", "auditd"], check=True, timeout=120)
    subprocess.run(["systemctl", "enable", "fapolicyd"], check=True, timeout=120)
    subprocess.run(["systemctl", "restart", "fapolicyd"], check=True, timeout=300)


if __name__ == "__main__":
    try:
        apply(*sys.argv[1:])
    except (TypeError, OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(f"REFUSED: {error}")
