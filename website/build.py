#!/usr/bin/env python3
"""Build the public website into docs/, which GitHub Pages serves as it stands.

    website/build.py            write the generated files
    website/build.py --check    fail if docs/ differs from a fresh build
    website/build.py --serve    build, then preview at http://127.0.0.1:8000/openwaf/

Sources: website/content/*.md and the guides under docs/. Each page yields HTML
and a clean Markdown copy under docs/markdown/. Needs the pinned Hugo.
"""
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DOCS = ROOT / "docs"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))

import diagrams  # noqa: E402
from artwork import read_png  # noqa: E402

BASE = "https://cyber-aus-wg.github.io/openwaf/"
REPOSITORY = "https://github.com/cyber-aus-wg/openwaf"
MANIFEST = HERE / "generated.txt"

# Guides are published only when listed here.
GUIDES = [
    "getting-started.md", "test-vm.md", "protection/README.md",
    "monitoring/README.md", "monitoring/operations.md", "monitoring/how-to.md", "monitoring/developer.md",
    "monitoring/triage.md", "maintenance/README.md", "maintenance/operations.md", "maintenance/how-to.md",
    "maintenance/developer.md", "maintenance/recovery/README.md",
    "administration/_index.md", "administration/getting-started.md", "administration/configuration.md",
    "administration/implementation.md", "administration/recovery.md", "administration/components/_index.md",
] + [f"administration/components/{c}/{n}.md" for c in ("portal", "management", "identity")
     for n in ("_index", "developer", "operations", "how-to")]

# Guides under docs/<feature>/ that are kept in the repository but not published. Each needs a reason.
EXCLUDED_GUIDES = {
    "maintenance/licence-review-pack.md": "Added on the working tree by feature 005; the owner of publication has not decided whether it is published.",
    "maintenance/release-gates.md": "Added on the working tree by feature 005; the owner of publication has not decided whether it is published.",
}

PAGES = {
    "home": ("OpenWAF | Self-hosted web application firewall",
             "A free, open-source web application firewall you run on your own infrastructure. In development.", ""),
    "deployment": ("Deployment options | OpenWAF",
                   "Where OpenWAF sits with one, two or three network interfaces, and how to check it.",
                   "deployment/"),
    "guides": ("Guides | OpenWAF", "Administrator tasks and contributor setup for OpenWAF.", "guides/"),
    "about": ("About OpenWAF and CyberAus", "What OpenWAF is, who publishes it and how to take part.", "about/"),
}


def guide_url(source):
    folder, name = posixpath.split(source)
    if name in ("README.md", "_index.md"):
        return f"{folder}/"
    return source[:-3] + ".html"


URLS = {**{k: v[2] for k, v in PAGES.items()}, **{guide_url(g): guide_url(g) for g in GUIDES}}
BY_SOURCE = {g: guide_url(g) for g in GUIDES}


def outside_code(text, change):
    """Apply `change` to everything except fenced blocks and code spans."""
    parts = re.split(r"(?ms)(^[ \t]*```.*?^[ \t]*```[ \t]*$|`[^`\n]*`)", text)
    return "".join(p if i % 2 else change(p) for i, p in enumerate(parts))


def links(text, resolve):
    def change(part):
        return re.sub(r"\]\(([^)\s]+)\)", lambda m: f"]({resolve(m.group(1))})", part)
    return outside_code(text, change)


def resolver(source, page_url, absolute):
    """Turn a link in a source file into a published link."""
    def relative(url):
        if absolute:
            return BASE + url
        here = posixpath.dirname(page_url + "index.html" if page_url.endswith("/") or not page_url else page_url)
        path, _, fragment = url.partition("#")
        out = posixpath.relpath(path or ".", here or ".")
        out = "./" if out == "." else out + ("/" if path.endswith("/") or not path else "")
        return out + (f"#{fragment}" if fragment else "")

    def resolve(target):
        if target.startswith("page:"):
            key, _, fragment = target[5:].partition("#")
            return relative(URLS[key] + (f"#{fragment}" if fragment else ""))
        if re.match(r"[a-z]+:|#", target):
            return target
        path, _, fragment = target.partition("#")
        full = posixpath.normpath(posixpath.join("docs", posixpath.dirname(source), path))
        suffix = f"#{fragment}" if fragment else ""
        inside = full[5:] if full.startswith("docs/") else None
        if inside in BY_SOURCE:
            return relative(BY_SOURCE[inside] + suffix)
        return f"{REPOSITORY}/blob/main/{full}{suffix}"
    return resolve


def split_front_matter(text):
    match = re.match(r"(?s)^---\n(.*?)\n---\n", text)
    if not match:
        return None, text
    title = re.search(r"(?m)^title:\s*(.+)$", match.group(1))
    return title.group(1).strip().strip('"') if title else None, text[match.end():]


def cards(sections):
    return '<div class="cards">\n' + "".join(f'<article class="card">\n\n{s.strip()}\n\n</article>\n'
                                            for s in sections) + "</div>"


def features(for_html):
    text = (HERE / "content/features.md").read_text()
    if not for_html:
        return text
    head, *items = re.split(r"(?m)^(?=### )", text)
    return head + cards(items)


def preview(for_html, resolve):
    items = [("two", "Two interfaces", "For a dedicated appliance with separate incoming and server networks."),
             ("three", "Three interfaces", "For an organisation with a dedicated management network."),
             ("one", "One interface", "For an existing host or virtual machine.")]
    sections = []
    for key, title, text in items:
        link = f"[{title}: how it is wired](page:deployment#{key}-interface{'' if key == 'one' else 's'})"
        drawing = diagrams.figure(key, f"home-{key}", "assets/brand/openwaf-mark.png") if for_html else ""
        sections.append(f"### {title}\n\n{text}\n\n{drawing}\n\n{link}")
    return cards(sections) if for_html else "\n\n".join(sections)


def expand(key, text, page_url, for_html):
    root = "../" * page_url.count("/")
    text = text.replace("{{features}}", features(for_html))
    text = text.replace("{{deployment-preview}}", preview(for_html, None))
    for name in diagrams.FIGURES:
        marker = "{{figure:%s}}" % name
        if marker in text:
            text = text.replace(marker, diagrams.figure(name, name, root + "assets/brand/openwaf-mark.png")
                                if for_html else diagrams.figure_markdown(name))
    width, height, _ = read_png(DOCS / "assets/brand/openwaf-logo.png")
    text = text.replace("{{w:openwaf}}", str(round(width * 160 / height))).replace("{{h:openwaf}}", "160")
    text = text.replace("asset:", root + "assets/" if for_html else BASE + "assets/")
    if for_html:
        for marker, html in (("<!--hero-->", '<section class="hero"><div>\n'), ("<!--hero-figure-->", "\n</div><div>"),
                             ("<!--/hero-->", "</div></section>")):
            text = text.replace(marker, html)
    return text


def clean_markdown(text):
    """Plain Markdown: no layout HTML, no attribute blocks."""
    text = re.sub(r"<!--.*?-->", "", text)
    text = re.sub(r'\[<img [^>]*alt="([^"]*)"[^>]*>\]', r"[\1]", text)
    text = re.sub(r"<img [^>]*>\n*", "", text)
    text = re.sub(r"<span [^>]*>(.*?)</span>", r"\1", text)
    text = outside_code(text, lambda p: re.sub(r"(?<=\))\{\.[^}]*\}|[ \t]*\{#[a-z0-9-]+\}", "", p))
    heading = re.search(r"(?m)^# .+\n", text)
    if heading and heading.start():                   # the page heading leads
        text = heading.group(0) + "\n" + text[:heading.start()] + text[heading.end():]
    return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"


def pages():
    """Yield (key, section, title, description, url, markdown path, source folder, body)."""
    for key, (title, description, url) in PAGES.items():
        name = "index" if key == "home" else key
        yield (key, key, title, description, url, f"markdown/{name}.md", "", (HERE / f"content/{name}.md").read_text())
    for source in GUIDES:
        heading, body = split_front_matter((DOCS / source).read_text())
        if not body.lstrip().startswith("# "):
            body = f"# {heading}\n\n{body}"
        heading = re.search(r"(?m)^# (.+)$", body).group(1).strip()
        first = re.search(r"(?m)^(?![#>|\-\d`\s])(.+(?:\n(?![#>|\-`\n]).+)*)", body.split("\n", 1)[1])
        summary = re.sub(r"\[([^\]]*)\]\([^)]*\)|[*_`]", r"\1", first.group(1)) if first else f"{heading}."
        url = guide_url(source)
        qualifier = posixpath.dirname(source).split("/")[-1].title()
        title = f"{heading} ({qualifier}) | OpenWAF" if qualifier else f"{heading} | OpenWAF"
        yield (url, "guides", title, " ".join(summary.split())[:200], url,
               f"markdown/guides/{source.replace('_index', 'index')}", source, body)


def llms():
    def item(title, path, text):
        return f"- [{title}]({path if path.startswith('http') else BASE + path}): {text}"

    def source(title, path, text, kind="blob"):
        return item(title, f"{REPOSITORY}/{kind}/main/{path}", text)
    return "\n".join([
        "# OpenWAF", "",
        "> A self-hosted, open-source web application firewall published by CyberAus. In development: there is no "
        "release and it is not validated for production.", "",
        "## Understand OpenWAF", "",
        item("Overview", "markdown/index.md", "Purpose, availability and request flow."),
        item("Features", "markdown/features.md", "Planned benefits, mechanisms, limits and current status."),
        item("Deployment", "markdown/deployment.md", "Network layouts and how to check a setup."),
        item("Guides", "markdown/guides.md", "Operator and contributor guidance, and what is missing."), "",
        "## Operate and recover", "",
        item("Protection", "markdown/guides/protection/README.md", "Publish a site, permitted defaults, exceptions."),
        item("Configuration", "markdown/guides/administration/configuration.md", "Portal and identity settings."),
        item("Monitoring", "markdown/guides/monitoring/README.md", "Monitoring services, operations and triage."),
        item("Maintenance", "markdown/guides/maintenance/README.md", "Updates and release decisions."),
        item("Recovery", "markdown/guides/maintenance/recovery/README.md", "Backup custody and restore order."), "",
        "## Design documents and specifications", "",
        "The design documents are the input for the feature specifications under `specs/`, and agents implement "
        "the specifications. Those dated 21 December 2026 still describe five features; 006 (setup wizard) and "
        "007 (Docker distribution) were added on 23 December.", "",
        source("Design index", "design/README.md", "What each design document holds and later decisions."),
        source("Design", "design/OpenWAF-design.md", "Problem, goals, features, component decisions and tests."),
        source("Implementation plan", "design/OpenWAF-implementation-plan.md", "Implementation order and theme mapping."),
        source("Portal design", "design/OpenWAF-portal.md", "Administration boundaries and documentation."),
        source("Test plan", "design/OpenWAF-test-plan.md", "Cases, verdicts, evidence and release criteria."),
        source("Constitution amendment for 006 and 007", "design/constitution-amendment-006-007.md",
               "Applied on 23 December 2026 as constitution 2.0.0."),
        source("Specification reading copy", "design/OpenWAF-specifications.md",
               "A dated reading copy (21 December 2026) for people, not regenerated."),
        source("Agent instructions", "AGENTS.md", "How agents work from the specifications."),
        source("Feature specifications", "specs", "What agents implement.", "tree"), "",
        "## Project and community", "",
        item("About", "markdown/about.md", "Publisher and contribution options."),
        item("GitHub", REPOSITORY, "Source, specifications and project status."),
        item("CyberAus LinkedIn group", "https://www.linkedin.com/groups/40991368/", "Community discussion."), ""])


def build(target):
    """Write every generated file below `target`."""
    hugo = shutil.which("hugo") or str(Path.home() / ".local/bin/hugo")
    width, height, _ = read_png(DOCS / "assets/brand/openwaf-logo.png")
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        shutil.copytree(HERE / "layouts", work / "layouts")
        for name in ("list.html", "home.html"):
            shutil.copy(work / "layouts/_default/single.html", work / "layouts/_default" / name)
        (work / "content").mkdir()
        (work / "hugo.json").write_text(json.dumps({
            "baseURL": BASE, "disableKinds": ["taxonomy", "term", "section", "sitemap", "RSS", "robotsTXT", "404"],
            "disableHugoGeneratorInject": True,
            "markup": {"goldmark": {"renderer": {"unsafe": True},
                                    "parser": {"attribute": {"block": True, "title": True}},
                                    "renderHooks": {"link": {"useEmbedded": "never"},
                                                    "image": {"useEmbedded": "never"}}},
                       "highlight": {"codeFences": False}}}))
        for number, (key, section, title, description, url, markdown, source, body) in enumerate(pages()):
            html = links(expand(key, body, url, True), resolver(source, url, False))
            # Link "buttons": Goldmark has no inline attributes, so write the anchor.
            html = re.sub(r"\[([^\]]+)\]\(([^)]+)\)\{((?:\.[a-z]+ ?)+)\}",
                          lambda m: f'<a class="{m.group(3).replace(".", "")}" href="{m.group(2)}">{m.group(1)}</a>', html)
            root = "../" * url.count("/")
            params = {"title": title, "description": description, "canonical": BASE + url, "root": root,
                      "home": root or "./", "section": section, "markdown": markdown,
                      "logowidth": round(width * 60 / height)}
            if key != "home":
                params["url"] = "/" + url
            (work / "content" / ("_index.md" if key == "home" else f"p{number:02}.md")).write_text(
                json.dumps(params) + "\n\n" + html)
            plain = clean_markdown(links(expand(key, body, url, False), resolver(source, url, True)))
            (target / markdown).parent.mkdir(parents=True, exist_ok=True)
            (target / markdown).write_text(plain)
        (target / "markdown/features.md").write_text(
            clean_markdown(links(features(False), resolver("", "", True))))
        done = subprocess.run([hugo, "--source", str(work), "--destination", str(work / "public"), "--quiet"],
                              capture_output=True, text=True)
        if done.returncode:
            raise SystemExit(f"hugo failed:\n{done.stdout}{done.stderr}")
        shutil.copytree(work / "public", target, dirs_exist_ok=True)
    (target / "assets").mkdir(exist_ok=True)
    shutil.copy(HERE / "site.css", target / "assets/site.css")
    (target / "llms.txt").write_text(llms())
    (target / ".nojekyll").write_text("")
    return sorted(p.relative_to(target).as_posix() for p in target.rglob("*")
                  if p.is_file() and not p.relative_to(target).as_posix().startswith("assets/brand/"))


def fresh(folder):
    """Build into an empty folder that already holds the brand images."""
    target = Path(folder)
    return build(target)


def main(argv):
    with tempfile.TemporaryDirectory() as folder:
        files = fresh(folder)
        old = MANIFEST.read_text().split() if MANIFEST.exists() else []
        if "--check" in argv:
            stale = [f for f in files if not (DOCS / f).is_file()
                     or (DOCS / f).read_bytes() != (Path(folder) / f).read_bytes()]
            stale += [f for f in old if f not in files]
            if stale:
                raise SystemExit("docs/ is not the current build; run website/build.py: " + ", ".join(stale[:8]))
            return
        for name in old:
            if name not in files:
                (DOCS / name).unlink(missing_ok=True)
        for name in files:
            (DOCS / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(Path(folder) / name, DOCS / name)
        MANIFEST.write_text("".join(f"{f}\n" for f in files))
        print(f"wrote {len(files)} files to docs/")
    if "--serve" in argv:
        with tempfile.TemporaryDirectory() as preview_root:
            os.symlink(DOCS, Path(preview_root) / "openwaf")
            print("http://127.0.0.1:8000/openwaf/")
            subprocess.run([sys.executable, "-I", "-m", "http.server", "8000", "--bind", "127.0.0.1",
                            "--directory", preview_root])


if __name__ == "__main__":
    main(sys.argv[1:])
