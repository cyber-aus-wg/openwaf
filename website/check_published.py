#!/usr/bin/env python3
"""Post-deployment check: fetch every published file and fail on a wrong status or content type.

    website/check_published.py BASE_URL

BASE_URL is where the site is served, for example the Pages address ending in a slash. Each
file the build writes (website/generated.txt) is fetched with GET. A file passes when the
response is 200 and its content type is one the extension allows. An extension that is not
listed fails, so a new kind of file must be added here on purpose. Exit 0 when every file
passes, 1 when any fails, 2 when the manifest cannot be read.
"""
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPECTED = {
    ".html": ("text/html",),
    ".css": ("text/css",),
    ".txt": ("text/plain",),
    ".md": ("text/markdown", "text/plain"),
    ".png": ("image/png",),
    ".svg": ("image/svg+xml",),
    ".json": ("application/json",),
    ".xml": ("application/xml", "text/xml"),
}
# Files served without a content-type rule: the status alone is checked.
ANY_TYPE = {".nojekyll"}
AGENT = "openwaf-publication-check"


def manifest():
    return (HERE / "generated.txt").read_text(encoding="utf-8").split()


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.status, response.headers.get("Content-Type", "")


def check(base, paths):
    """Return (path, reason) for each file that fails. An empty list means every file passes."""
    failures = []
    for path in paths:
        url = urllib.parse.urljoin(base, urllib.parse.quote(path))
        try:
            status, content_type = fetch(url)
        except urllib.error.HTTPError as error:
            failures.append((path, f"status {error.code}"))
            continue
        except (urllib.error.URLError, OSError) as error:
            failures.append((path, f"unreachable: {getattr(error, 'reason', error)}"))
            continue
        if status != 200:
            failures.append((path, f"status {status}"))
            continue
        kind = content_type.split(";")[0].strip().lower()
        suffix = Path(path).suffix.lower()
        if Path(path).name in ANY_TYPE:
            continue
        allowed = EXPECTED.get(suffix)
        if allowed is None:
            failures.append((path, f"no content type rule for {suffix or 'this name'}"))
        elif kind not in allowed:
            failures.append((path, f"content type {kind or 'none'} is not {' or '.join(allowed)}"))
    return failures


def main(argv):
    if len(argv) != 1 or not argv[0].startswith(("http://", "https://")):
        print("usage: check_published.py https://host/path/", file=sys.stderr)
        return 2
    try:
        paths = manifest()
    except OSError as error:
        print(f"cannot read the manifest: {error}", file=sys.stderr)
        return 2
    failures = check(argv[0], paths)
    for path, reason in failures:
        print(f"FAIL {path}: {reason}")
    print(f"{len(paths) - len(failures)} of {len(paths)} published files passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
