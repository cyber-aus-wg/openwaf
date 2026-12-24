"""Provenance of a rule release (FR-008-04, RULE-04).

    verify(archive, signature, keyring, fingerprint, digest) -> {"ok", "reason", "signer", "digest"}
    check_redirect(urls) -> {"ok", "reason"}
    admit(archive, signature, keyring, fingerprint, digest, extract) -> verdict; extract runs once, only if ok

The upstream OpenPGP signature proves source provenance only (plan, step 4). Verification uses the
distribution's OpenPGP tool (gpg) in a throw-away home folder with an isolated keyring that holds
only the pinned signer. Nothing is fetched from the feed or from metadata, and no trust is created
here. Reasons are the codes this feature defines for the provenance check; they are not in the
shared table yet and are listed in the 008 handoff for review.

Order of checks: signature (bad, unknown, expired or revoked key), then the pinned fingerprint,
then the approved content digest. A failure at any step returns before extraction.
"""
import hashlib
import os
import ssl
import subprocess
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

APPROVED_ORIGIN_HOST = "github.com"
APPROVED_ORIGIN_PATH = "/coreruleset/coreruleset/releases/"
APPROVED_API_HOST = "api.github.com"
REDIRECT_HOSTS = {"objects.githubusercontent.com", "release-assets.githubusercontent.com"}


def refused(reason):
    return {"ok": False, "reason": reason, "signer": None, "digest": None}


def content_digest(path):
    return "sha256:" + hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_signature(archive, signature, keyring):
    """Return (reason, primary fingerprint) from gpg's status output; reason None when good."""
    with tempfile.TemporaryDirectory(prefix="openwaf-008-gpg-") as home:
        os.chmod(home, 0o700)
        command = ["gpg", "--homedir", home, "--batch", "--no-options", "--no-default-keyring",
                   "--keyring", str(Path(keyring).resolve()), "--trust-model", "always",
                   "--status-fd", "1", "--verify", str(Path(signature).resolve()), str(Path(archive).resolve())]
        result = subprocess.run(command, capture_output=True, text=True, timeout=120)
    keys = {}
    for line in result.stdout.splitlines():
        if not line.startswith("[GNUPG:] "):
            continue
        name, _, rest = line[len("[GNUPG:] "):].partition(" ")
        keys.setdefault(name, rest)
    if "BADSIG" in keys:
        return "SIGNATURE_INVALID", None
    if "REVKEYSIG" in keys:
        return "KEY_REVOKED", None
    if "EXPKEYSIG" in keys:
        return "KEY_EXPIRED", None
    if "EXPSIG" in keys:
        return "SIGNATURE_EXPIRED", None
    if "NO_PUBKEY" in keys or "ERRSIG" in keys:
        return "UNKNOWN_SIGNER", None
    if "VALIDSIG" in keys:
        return None, keys["VALIDSIG"].split()[-1].upper()
    return "SIGNATURE_INVALID", None


def verify(archive, signature, keyring, fingerprint, digest):
    reason, primary = verify_signature(archive, signature, keyring)
    if reason:
        return refused(reason)
    if primary != fingerprint.upper():
        return refused("SIGNER_MISMATCH")
    actual = content_digest(archive)
    if actual != digest:
        return refused("DIGEST_MISMATCH")
    return {"ok": True, "reason": None, "signer": primary, "digest": actual}


def check_redirect(urls):
    """Approve an origin chain: the first URL on the approved listing or archive path, then only
    redirects to the platform's release-asset hosts over HTTPS (review.md Q9a)."""
    if not urls:
        return {"ok": False, "reason": "UNAPPROVED_SOURCE"}
    first = urlsplit(urls[0])
    approved_first = first.scheme == "https" and (
        (first.hostname == APPROVED_ORIGIN_HOST and first.path.startswith(APPROVED_ORIGIN_PATH))
        or (first.hostname == APPROVED_API_HOST and first.path.startswith("/repos/coreruleset/coreruleset/")))
    if not approved_first:
        return {"ok": False, "reason": "UNAPPROVED_SOURCE"}
    for hop in urls[1:]:
        parts = urlsplit(hop)
        if parts.scheme != "https" or parts.hostname not in REDIRECT_HOSTS:
            return {"ok": False, "reason": "REDIRECT_REFUSED"}
    return {"ok": True, "reason": None}


def admit(archive, signature, keyring, fingerprint, digest, extract):
    verdict = verify(archive, signature, keyring, fingerprint, digest)
    if not verdict["ok"]:
        return verdict
    extract(archive)
    return verdict



class RedirectRefused(Exception):
    pass


class _ApprovedRedirects(urllib.request.HTTPRedirectHandler):
    """Records each hop and refuses any hop outside the release-asset hosts, before it is requested."""

    def __init__(self):
        self.chain = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parts = urlsplit(newurl)
        if parts.scheme != "https" or parts.hostname not in REDIRECT_HOSTS:
            raise RedirectRefused(newurl)
        self.chain.append(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def https_get(url, cafile=None, timeout=60):
    """GET url over verified HTTPS (certificate and host name checked). Returns the body, the
    redirect chain and the declared length, or a refusal reason. cafile is for tests only."""
    context = ssl.create_default_context(cafile=cafile)
    context.check_hostname = True
    context.verify_mode = ssl.CERT_REQUIRED
    redirects = _ApprovedRedirects()
    opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=context), redirects)
    try:
        with opener.open(url, timeout=timeout) as response:
            body = response.read()
            declared = int(response.headers.get("Content-Length", len(body)))
    except RedirectRefused:
        return {"ok": False, "reason": "REDIRECT_REFUSED", "body": b""}
    except urllib.error.HTTPError as error:
        wait = error.headers.get("Retry-After", "")
        if error.code == 429 or (error.code == 403 and (wait or error.headers.get("X-RateLimit-Remaining") == "0")):
            return {"ok": False, "reason": "RATE_LIMITED", "body": b"",
                    "retryAfterSeconds": int(wait) if wait.isdigit() else 3600}
        return {"ok": False, "reason": "TRANSFER_FAILED", "body": b""}
    except urllib.error.URLError as error:
        if isinstance(error.reason, ssl.SSLError):
            return {"ok": False, "reason": "TLS_FAILED", "body": b""}
        return {"ok": False, "reason": "TRANSFER_FAILED", "body": b""}
    except (ssl.SSLError, TimeoutError, OSError):
        return {"ok": False, "reason": "TRANSFER_FAILED", "body": b""}
    return {"ok": True, "reason": None, "chain": [url] + redirects.chain, "body": body,
            "contentLength": declared}


def fetch(url, destination, transport=None, cafile=None):
    """Fetch exact release bytes from an approved origin. Nothing is written unless the origin, every
    redirect hop and the declared length pass. The bytes are then verified with verify() by the caller."""
    origin = check_redirect([url])
    if not origin["ok"]:
        return refused(origin["reason"])
    if transport is None:
        transport = lambda address: https_get(address, cafile=cafile)  # noqa: E731
    result = transport(url)
    if result.get("ok") is False:
        return refused(result["reason"])
    chain = check_redirect(result["chain"])
    if not chain["ok"]:
        return refused(chain["reason"])
    body = result["body"]
    if len(body) != result["contentLength"]:
        return refused("TRUNCATED")
    Path(destination).write_bytes(body)
    return {"ok": True, "reason": None, "signer": None, "digest": content_digest(destination),
            "path": str(destination)}
