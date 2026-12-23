#!/usr/bin/env python3
"""Project a sanitised inventory into the portal and guides, then publish atomically.

    portal/build.py publish INVENTORY.json --out DIR [--web WWWROOT] [--allow-host NAME]...
    portal/build.py revoke COMPONENT --out DIR

DIR/current points at the live revision. A rejected candidate leaves it in place,
marked stale. Revocations are recorded beside the revisions and apply to every
later publication, including a rollback. Exit 0 published, 1 rejected, 2 error.
"""
import argparse
import contextlib
import fcntl
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import contracts  # noqa: E402

GUIDES = ("developer", "operations", "how-to")
SECRET = re.compile(r"(?i)(password|passwd|secret|token|api_?key)=[^\s<\"']+"
                    r"|BEGIN [A-Z ]*PRIVATE KEY|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{36}")


class Rejected(Exception):
    def __init__(self, reasons, detail=""):
        self.reasons = sorted(set(reasons))
        super().__init__(f"{' '.join(self.reasons)} {detail}".strip())


def copy_tree(source, target):
    shutil.copytree(source, target, dirs_exist_ok=True)


def write_json(path, value):
    """Replace a file in one step so a reader never sees part of it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".new")
    temporary.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def read_json(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def safe_https(link, hosts=None):
    parts = urlsplit(link)
    return (parts.scheme == "https" and bool(parts.hostname) and not parts.username and not parts.password
            and not parts.query and not parts.fragment and (hosts is None or parts.hostname in hosts))


def project(inventory, metadata, docs, allowed_hosts, revoked=()):
    """Return the portal document, or raise Rejected naming every defect."""
    codes = contracts.check("asset", inventory, {})
    if codes:
        raise Rejected(codes, "inventory")
    reasons, entries = [], []
    for component in inventory["components"]:
        ident = component["id"]
        if not component["managed"] or ident in revoked:
            continue
        meta = metadata.get(ident)
        if meta is None:
            reasons.append("MISSING_METADATA")
            continue
        if any(not (docs / "components" / ident / f"{g}.md").is_file() for g in GUIDES):
            reasons.append("MISSING_GUIDE")
        guides = {"developer": f"/docs/components/{ident}/developer/",
                  "operations": f"/docs/components/{ident}/operations/",
                  "howTo": f"/docs/components/{ident}/how-to/"}
        destination = meta.get("destination", guides["operations"])
        if component["management"] == "native-ui":
            if not safe_https(destination, allowed_hosts):
                reasons.append("UNSAFE_LINK")
        elif destination != guides["operations"]:
            reasons.append("UNSAFE_LINK")
        if not safe_https(meta.get("upstream", "")):
            reasons.append("UNSAFE_LINK")
        entries.append({"componentId": ident, "name": component["name"], "version": component["version"],
                        "purpose": component["purpose"], "management": component["management"],
                        "destination": destination, "guides": guides, "upstream": meta.get("upstream", "")})
    if SECRET.search(json.dumps(entries)):
        reasons.append("SECRET_BEARING")
    if reasons:
        raise Rejected(reasons)
    document = {"schemaVersion": "1.0.0", "release": inventory["release"],
                "entries": sorted(entries, key=lambda e: e["name"])}
    codes = contracts.check("portal-entry", document, {})
    if codes:
        raise Rejected(codes, "projection")
    return document


def assemble_content(docs, document, content):
    """Guides for the appliance, plus component guides for listed components only."""
    listed = {e["componentId"] for e in document["entries"]}
    for source in sorted(docs.rglob("*.md")):
        relative = source.relative_to(docs)
        if relative.parts[0] == "components" and len(relative.parts) > 2 and relative.parts[1] not in listed:
            continue
        text = source.read_text(encoding="utf-8")
        if SECRET.search(text):
            raise Rejected(["SECRET_BEARING"], str(relative))
        target = content / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")


def hugo(content, target, work, recovery):
    site = work / ("recovery-site" if recovery else "docs-site")
    copy_tree(ROOT / "portal/hugo", site)
    copy_tree(content, site / "content")
    (site / "static").mkdir(exist_ok=True)
    for name in ("logo.png", "logo-dark.png"):
        shutil.copy(ROOT / "artwork" / name, site / "static" / name)
    command = ["hugo", "--source", str(site), "--destination", str(target), "--quiet",
               "--baseURL", "/" if recovery else "/docs/"]
    env = {**os.environ, "HUGO_RELATIVEURLS": str(recovery).lower(), "HUGO_UGLYURLS": str(recovery).lower()}
    done = subprocess.run(command, capture_output=True, text=True, env=env, timeout=300)
    if done.returncode:
        raise Rejected(["BUILD_FAILED"], (done.stdout + done.stderr).strip()[-600:])


def switch(out, revision):
    link = out / "current.new"
    link.unlink(missing_ok=True)
    link.symlink_to(Path("releases") / revision.name)
    link.replace(out / "current")


@contextlib.contextmanager
def locked(out):
    """One change of the live revision or of the revocation list at a time."""
    out.mkdir(parents=True, exist_ok=True)
    with open(out / ".lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


ITEM = re.compile(r'(<li>)?<a\s[^>]*?href="([^"]*)"[^>]*>(.*?)</a>(</li>)?', re.DOTALL)


def unlink(folder, component):
    """Remove every link in a built guide tree that leads to the component's guides."""
    withdrawn = (folder / "components" / component).resolve()
    for page in folder.rglob("*.html"):
        def replace(match, page=page):
            opened, href, label, closed = match.groups()
            path = html.unescape(href).split("#")[0].split("?")[0]
            if not path or re.match(r"[a-z]+:|//", path):
                return match.group(0)
            target = (folder / path.removeprefix("/docs/") if path.startswith("/") else page.parent / path).resolve()
            if target != withdrawn and withdrawn not in target.parents and target != withdrawn.with_suffix(".html"):
                return match.group(0)
            return "" if opened and closed else f"{opened or ''}{label}{closed or ''}"

        text = page.read_text(encoding="utf-8")
        if (changed := ITEM.sub(replace, text)) != text:
            page.write_text(changed, encoding="utf-8")


def withdraw(revision, component):
    """Take a component out of a revision that is not live."""
    document = read_json(revision / "data/portal.json", None)
    document["entries"] = [e for e in document["entries"] if e["componentId"] != component]
    write_json(revision / "data/portal.json", document)
    write_json(revision / "routes.json", routes(document))
    for name in ("docs", "recovery"):
        unlink(revision / name, component)
        shutil.rmtree(revision / name / "components" / component, ignore_errors=True)


def new_revision(out, name):
    (out / "releases").mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=f"{name}-", dir=out / "releases"))


def routes(document):
    return {"release": document["release"],
            "external": sorted(e["destination"] for e in document["entries"] if e["management"] == "native-ui")}


def publish(inventory, metadata, docs, out, allowed_hosts, web=None):
    revision = None
    try:
        revoked = read_json(out / "revoked.json", [])
        document = project(inventory, metadata, docs, allowed_hosts, revoked)
        revision = new_revision(out, document["release"])
        revision.chmod(0o755)
        if web:
            copy_tree(web, revision)
        with tempfile.TemporaryDirectory() as work:
            content = Path(work) / "content"
            assemble_content(docs, document, content)
            hugo(content, revision / "docs", Path(work), recovery=False)
            hugo(content, revision / "recovery", Path(work), recovery=True)
        write_json(revision / "data/portal.json", document)
        write_json(revision / "data/status.json", {"release": document["release"], "generatedAt": now(), "stale": False})
        write_json(revision / "routes.json", routes(document))
        with locked(out):
            # Anything withdrawn while this candidate was building stays withdrawn.
            for component in set(read_json(out / "revoked.json", [])) - set(revoked):
                withdraw(revision, component)
            document = read_json(revision / "data/portal.json", None)
            switch(out, revision)
    except Rejected as error:
        if revision:
            shutil.rmtree(revision, ignore_errors=True)
        live = out / "current/data/status.json"
        if live.is_file():
            write_json(live, {**read_json(live, {}), "stale": True, "reasons": error.reasons, "staleSince": now()})
        raise
    return document


def revoke(component, out):
    """Withdraw a component now, without rebuilding anything."""
    with locked(out):
        write_json(out / "revoked.json", sorted({*read_json(out / "revoked.json", []), component}))
        current = out / "current"
        if not current.exists():
            return
        revision = new_revision(out, "revoked")
        revision.chmod(0o755)
        copy_tree(current.resolve(), revision)
        withdraw(revision, component)
        switch(out, revision)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    actions = parser.add_subparsers(dest="action", required=True)
    one = actions.add_parser("publish")
    one.add_argument("inventory")
    one.add_argument("--web")
    one.add_argument("--allow-host", action="append", default=[])
    one.add_argument("--metadata", default=str(ROOT / "portal/data/components.json"))
    one.add_argument("--docs", default=str(ROOT / "docs/administration"))
    two = actions.add_parser("revoke")
    two.add_argument("component")
    for command in (one, two):
        command.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    try:
        if args.action == "revoke":
            revoke(args.component, Path(args.out))
        else:
            load = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
            publish(load(args.inventory), load(args.metadata), Path(args.docs), Path(args.out),
                    set(args.allow_host), args.web)
    except Rejected as error:
        print(f"rejected: {error}", file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print("published")
    return 0


if __name__ == "__main__":
    sys.exit(main())
