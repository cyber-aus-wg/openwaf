"""Diagrams and their text equivalents, authored once for HTML and Markdown."""
from html import escape

NAVY, TEAL, PALE = "#081838", "#0b6e6e", "#e8f6f4"

HERO_CAPTION = ("Visitors connect to OpenWAF. It checks each request and forwards permitted traffic to the right "
                "website, app or API. Administrators manage OpenWAF over a separate private connection.")

FIGURES = {
    "hero": ("How OpenWAF sits between visitors and your servers", HERO_CAPTION, [
        "Internet sends web requests to OpenWAF.",
        "OpenWAF forwards permitted requests to the Website, the Web API or the Web application.",
        "The Administrator reaches OpenWAF by a private connection only.",
        "There is no direct path from the Internet to the servers or to the administration portal."]),
    "two": ("Two interfaces", "Incoming requests and server traffic use separate networks.", [
        "Internet, then the perimeter firewall, then the incoming interface of OpenWAF.",
        "OpenWAF's private interface connects to the application servers.",
        "An approved device administers OpenWAF from the private side.",
        "Blocked: administration from the Internet, and any path to the servers that avoids OpenWAF."]),
    "one": ("One interface", "One network connection carries incoming requests and server traffic.", [
        "Internet, then the router, which forwards web requests to OpenWAF.",
        "OpenWAF reaches the application servers over the same network connection.",
        "An approved device administers OpenWAF through a private tunnel.",
        "Blocked: visitors reaching a server directly; each server accepts web requests from the proxy only."]),
    "three": ("Three interfaces", "Incoming requests, server connections and administration are separate.", [
        "Internet, then the perimeter firewall, then the incoming interface of OpenWAF.",
        "The server interface connects to the application servers.",
        "The management interface connects to the management network, where approved devices are.",
        "Blocked: the management portal from any network except the management network."]),
}


def box(x, y, w, h, lines, icon=None, fill="#fff"):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{NAVY}" stroke-width="1.5"/>']
    tx = x + w / 2
    if icon:
        out.append(f'<g transform="translate({x + 10},{y + h / 2 - 12})" fill="none" stroke="{TEAL}" '
                   f'stroke-width="2">{ICONS[icon]}</g>')
        tx = x + 40 + (w - 40) / 2
    first = y + h / 2 - (len(lines) - 1) * 9 + 5
    for i, line in enumerate(lines):
        out.append(f'<text x="{tx}" y="{first + i * 19}" text-anchor="middle">{escape(line)}</text>')
    return "".join(out)


ICONS = {
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2c6 6 6 14 0 20M12 2c-6 6-6 14 0 20"/>',
    "person": '<circle cx="12" cy="7" r="4"/><path d="M3 22c0-6 4-8 9-8s9 2 9 8"/>',
    "site": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M2 9h20"/>',
    "api": '<path d="M8 5 2 12l6 7M16 5l6 7-6 7"/>',
    "app": '<rect x="3" y="3" width="8" height="8"/><rect x="13" y="3" width="8" height="8"/>'
           '<rect x="3" y="13" width="8" height="8"/><rect x="13" y="13" width="8" height="8"/>',
}


def line(points, dashed=False, marker="a"):
    dash = ' stroke-dasharray="7 5"' if dashed else ""
    d = "M" + " L".join(f"{x} {y}" for x, y in points)
    return f'<path d="{d}" fill="none" stroke="{NAVY}" stroke-width="2"{dash} marker-end="url(#{marker})"/>'


def label(x, y, text, anchor="middle"):
    return f'<text class="small" x="{x}" y="{y}" text-anchor="{anchor}">{escape(text)}</text>'


def svg(key, ident, width, height, parts, css):
    title, caption, items = FIGURES[key]
    return (f'<svg class="{css}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="{ident}-t {ident}-d" '
            f'style="max-width:{width}px"><title id="{ident}-t">{escape(title)}</title>'
            f'<desc id="{ident}-d">{escape(" ".join(items))}</desc>'
            f'<defs><marker id="{ident}-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto"><path d="M0 0 10 5 0 10z" fill="{NAVY}"/></marker></defs>'
            + "".join(parts).replace("url(#a)", f"url(#{ident}-a)") + "</svg>")


def openwaf(x, y, w, h, mark):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{PALE}" stroke="{TEAL}" stroke-width="3"/>'
            f'<image href="{mark}" x="{x + 20}" y="{y + 10}" width="{w - 40}" height="{h - 62}" '
            f'preserveAspectRatio="xMidYMid meet"/>'
            f'<text class="brand" x="{x + w / 2}" y="{y + h - 20}" text-anchor="middle">OpenWAF</text>')


def legend(x, y):
    return (f'<path d="M{x} {y}h34" stroke="{NAVY}" stroke-width="2"/>' + label(x + 42, y + 5, "Web requests", "start")
            + f'<path d="M{x + 165} {y}h34" stroke="{NAVY}" stroke-width="2" stroke-dasharray="7 5"/>'
            + label(x + 207, y + 5, "Private administration", "start"))


def hero(ident, mark):
    wide = [
        box(6, 80, 160, 66, ["Internet"], "globe"), box(6, 270, 160, 66, ["Administrator"], "person"),
        openwaf(232, 112, 180, 192, mark),
        box(474, 36, 170, 66, ["Website"], "site"), box(474, 175, 170, 66, ["Web API"], "api"),
        box(474, 314, 170, 66, ["Web", "application"], "app"),
        line([(166, 113), (199, 113), (199, 175), (230, 175)]),
        line([(166, 303), (199, 303), (199, 245), (230, 245)], dashed=True),
        label(116, 362, "Private access"),
        line([(412, 160), (442, 160), (442, 69), (472, 69)]), line([(412, 208), (472, 208)]),
        line([(412, 256), (442, 256), (442, 347), (472, 347)]), legend(130, 410)]
    tall = [
        box(8, 8, 150, 62, ["Internet"], "globe"), box(202, 8, 150, 62, ["Administrator"], "person"),
        line([(83, 70), (83, 108), (140, 108), (140, 138)]),
        line([(277, 70), (277, 108), (220, 108), (220, 138)], dashed=True), label(281, 130, "Private access"),
        openwaf(90, 140, 180, 176, mark),
        box(100, 350, 190, 62, ["Website"], "site"), box(100, 428, 190, 62, ["Web API"], "api"),
        box(100, 506, 190, 62, ["Web", "application"], "app"),
        line([(90, 230), (50, 230), (50, 381), (98, 381)]), line([(90, 230), (50, 230), (50, 459), (98, 459)]),
        line([(90, 230), (50, 230), (50, 537), (98, 537)]), legend(2, 600)]
    return (svg("hero", ident + "-w", 650, 425, wide, "diagram wide")
            + svg("hero", ident + "-n", 360, 615, tall, "diagram tall"))


def layout(key, ident, mark):
    entry = {"two": ["Perimeter firewall"], "one": ["Router"], "three": ["Perimeter firewall"]}[key]
    parts = [box(8, 8, 168, 56, ["Internet"], "globe"), box(8, 100, 168, 56, entry),
             line([(92, 64), (92, 98)]), openwaf(20, 210, 160, 150, mark), line([(92, 156), (92, 208)])]
    admin = {"two": (["Approved", "device"], "private side"), "one": (["Approved", "device"], "private tunnel"),
             "three": (["Management", "network"], "management interface")}[key]
    parts += [box(204, 242, 152, 70, admin[0], "person"), line([(204, 277), (182, 277)], dashed=True),
              label(282, 332, admin[1])]
    server_note = {"two": "private interface", "one": "same interface", "three": "server interface"}[key]
    in_note = {"two": "incoming interface", "one": "one interface", "three": "incoming interface"}[key]
    parts += [label(100, 188, in_note, "start"), box(20, 418, 190, 62, ["Application", "servers"], "app"),
              line([(92, 360), (92, 416)]), label(100, 394, server_note, "start"), legend(2, 512)]
    return svg(key, ident, 360, 526, parts, "diagram")


def figure(key, ident, mark):
    title, caption, items = FIGURES[key]
    drawing = hero(ident, mark) if key == "hero" else layout(key, ident, mark)
    steps = "".join(f"<li>{escape(i)}</li>" for i in items)
    return (f'<figure>{drawing}<figcaption>{escape(caption)}</figcaption>'
            f'<details><summary>{escape(title)}: the diagram in words</summary><ul>{steps}</ul></details></figure>')


def figure_markdown(key):
    title, caption, items = FIGURES[key]
    return f"**Diagram: {title}.** {caption}\n\n" + "\n".join(f"- {i}" for i in items)
