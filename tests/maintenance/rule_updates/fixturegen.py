"""Test-time fixtures for feature 008: deterministic inert archives and disposable signing keys.

Nothing produced here is committed. Keys are generated into a caller's temporary folder and
discarded with it. The archive members are inert text, never executed. Archive bytes are
deterministic, so the digest recorded in tests/fixtures/rule-updates/archive/expected.json can be
checked independently with sha256sum.
"""
import gzip
import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FIXTURES = ROOT / "tests/fixtures/rule-updates"

MEMBERS = {
    "rules/REQUEST-901-INITIALIZATION.conf": "# synthetic inert member\nSecRule REQUEST_HEADERS:X-Synthetic \"@streq 1\" \"id:900001,phase:1,pass\"\n",
    "rules/REQUEST-949-BLOCKING-EVALUATION.conf": "# synthetic inert member\nSecRule TX \"@eq 0\" \"id:900002,phase:1,pass\"\n",
    "LICENSE": "Synthetic licence placeholder for fixtures only.\n",
}


def build_archive(path, members=MEMBERS):
    """Write a deterministic gzip-compressed tar archive of the members and return its sha256."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for name in sorted(members):
            data = members[name].encode()
            info = tarfile.TarInfo(name)
            info.size, info.mtime, info.mode = len(data), 0, 0o644
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            archive.addfile(info, io.BytesIO(data))
    compressed = gzip.compress(buffer.getvalue(), mtime=0)
    Path(path).write_bytes(compressed)
    return "sha256:" + hashlib.sha256(compressed).hexdigest()


def expected_archive():
    """The independently recorded expectation for the archive built from MEMBERS."""
    return json.loads((FIXTURES / "archive/expected.json").read_text())


def keypair(folder, name="signer"):
    """Disposable Ed25519 keypair in folder. Returns (private key path, public key PEM text)."""
    key, public = Path(folder) / f"{name}.key", Path(folder) / f"{name}.pub"
    subprocess.run(["openssl", "genpkey", "-algorithm", "ed25519", "-out", str(key)], check=True,
                   capture_output=True)
    subprocess.run(["openssl", "pkey", "-in", str(key), "-pubout", "-out", str(public)], check=True,
                   capture_output=True)
    return key, public.read_text()


def sign(folder, data, key):
    """Detached Ed25519 signature over data bytes."""
    source, signature = Path(folder) / "signed.bin", Path(folder) / "signed.sig"
    source.write_bytes(data)
    subprocess.run(["openssl", "pkeyutl", "-sign", "-inkey", str(key), "-rawin", "-in", str(source),
                    "-out", str(signature)], check=True, capture_output=True)
    return signature.read_bytes()


# OpenPGP helpers (T012). Keys are generated into a caller's temporary GNUPGHOME and are never
# committed. gpg needs a terminal to generate a revocation certificate, so that step is driven
# through a pseudo-terminal. Every key is synthetic.

def gpg_key(home, identity="Synthetic signer <signer@test.invalid>", faked_time=None, expire="0"):
    """Create an Ed25519 signing key in home and return its primary fingerprint."""
    home = Path(home)
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    command = ["gpg", "--homedir", str(home), "--batch", "--pinentry-mode", "loopback", "--passphrase", ""]
    if faked_time:
        command += ["--faked-system-time", faked_time]
    command += ["--quick-gen-key", identity, "ed25519", "sign", expire]
    subprocess.run(command, check=True, capture_output=True)
    listing = subprocess.run(["gpg", "--homedir", str(home), "--with-colons", "--list-keys"],
                             check=True, capture_output=True, text=True).stdout
    return next(line.split(":")[9] for line in listing.splitlines() if line.startswith("fpr:"))


def gpg_sign(home, data_path, fingerprint, signature_path, faked_time=None):
    """Write a detached OpenPGP signature over data_path made with the key fingerprint."""
    command = ["gpg", "--homedir", str(home), "--batch", "--yes", "--pinentry-mode", "loopback",
               "--passphrase", "", "--local-user", fingerprint, "--detach-sign", "--output",
               str(signature_path)]
    if faked_time:
        command += ["--faked-system-time", faked_time]
    subprocess.run(command + [str(data_path)], check=True, capture_output=True)
    return Path(signature_path)


def gpg_revocation(home, fingerprint, folder):
    """Generate a revocation certificate for fingerprint through a pseudo-terminal; return its path."""
    import os
    import pty
    import select
    import time

    out = Path(folder) / "revocation.asc"
    pid, fd = pty.fork()
    if pid == 0:
        os.execvp("gpg", ["gpg", "--homedir", str(home), "--yes", "--pinentry-mode", "loopback",
                          "--passphrase", "", "--output", str(out), "--gen-revoke", fingerprint])
    PROMPTS = (b"(y/N)", b"Your decision", b"optional", b"(N)o", b"okay")
    answers, buffer, deadline = [b"y\n", b"0\n", b"\n", b"y\n"], b"", time.time() + 60
    while time.time() < deadline:
        ready, _, _ = select.select([fd], [], [], 1)
        if ready:
            try:
                chunk = os.read(fd, 4096)
            except OSError:
                break
            if not chunk:
                break
            buffer += chunk
            if answers and any(prompt in buffer for prompt in PROMPTS):
                os.write(fd, answers.pop(0))
                buffer = b""
        if os.waitpid(pid, os.WNOHANG)[0]:
            break
    if not out.exists():
        raise RuntimeError("gpg did not write a revocation certificate")
    return out


def gpg_import(home, path):
    """Import a key or certificate into home (test helper)."""
    subprocess.run(["gpg", "--homedir", str(home), "--batch", "--import", str(path)], check=True,
                   capture_output=True)
