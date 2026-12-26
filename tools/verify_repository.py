#!/usr/bin/env python3
"""Offline structural checks for the OpenWAF repository.

Reads files and asks Git read-only questions. Never writes, never uses the
network. A pass says the specification set is internally consistent. It says
nothing about whether any appliance behaviour works.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

sys.dont_write_bytecode = True

FEATURES = (
    "001-appliance",
    "002-protection",
    "003-administration",
    "004-monitoring",
    "005-maintenance",
    "006-wizard",
    "007-docker",
    "008-rule-updates",
    "009-consolidation",
)
FEATURE_FILES = ("constitution-part.md", "spec.md", "plan.md", "tasks.md", "checklist.md")
# Features registered after the control baseline own no work orders. Each of
# their requirements inherits existing orders through a crosswalk instead:
# feature -> (file, section, columns, link the requirement row must carry).
CROSSWALK = "specs/006-007-controls.md"
INHERITING = {
    "006-wizard": (CROSSWALK, "Feature checks", 5, "](../006-007-controls.md)"),
    "007-docker": (CROSSWALK, "Feature checks", 5, "](../006-007-controls.md)"),
    "008-rule-updates": ("specs/008-rule-updates/plan.md", "Essential Eight", 3, "](plan.md#essential-eight)"),
    "009-consolidation": ("specs/009-consolidation/plan.md", "Essential Eight", 3, "](plan.md#essential-eight)"),
}
SHARED_FILES = (
    # Registered compiled-first Spec Kit documents. Existing control references remain stable.
    "specs/features.json",
    "specs/task-map.csv",
    "specs/requirement-map.csv",
    "specs/case-map.csv",
    "specs/control-owners.csv",
    "specs/deferred.md",
    "design/OpenWAF-v2.md",
    "design/dotnet-guidance.md",
    "specs/README.md",
    "START-OPENWAF-V2.md",
    "design/constitution-amendment-compiled-first.md",
    "specs/archive/README.md",
    "specs/archive/001-appliance/records.json",
    "specs/archive/002-protection/records.json",
    "specs/archive/003-administration/records.json",
    "specs/archive/004-monitoring/records.json",
    "specs/archive/005-maintenance/records.json",
    "specs/archive/006-wizard/records.json",
    "specs/archive/007-docker/records.json",
    "specs/archive/008-rule-updates/records.json",
    "specs/archive/009-consolidation/records.json",
    "specs/001-appliance/ARCHIVED.md",
    "specs/002-protection/ARCHIVED.md",
    "specs/003-administration/ARCHIVED.md",
    "specs/004-monitoring/ARCHIVED.md",
    "specs/005-maintenance/ARCHIVED.md",
    "specs/006-wizard/ARCHIVED.md",
    "specs/007-docker/ARCHIVED.md",
    "specs/008-rule-updates/ARCHIVED.md",
    "specs/009-consolidation/ARCHIVED.md",
    "specs/100-foundation/constitution-part.md",
    "specs/100-foundation/spec.md",
    "specs/100-foundation/plan.md",
    "specs/100-foundation/tasks.md",
    "specs/100-foundation/checklist.md",
    "specs/101-services/constitution-part.md",
    "specs/101-services/spec.md",
    "specs/101-services/plan.md",
    "specs/101-services/tasks.md",
    "specs/101-services/checklist.md",
    "specs/102-gateway/constitution-part.md",
    "specs/102-gateway/spec.md",
    "specs/102-gateway/plan.md",
    "specs/102-gateway/tasks.md",
    "specs/102-gateway/checklist.md",
    "specs/103-identity/constitution-part.md",
    "specs/103-identity/spec.md",
    "specs/103-identity/plan.md",
    "specs/103-identity/tasks.md",
    "specs/103-identity/checklist.md",
    "specs/104-events/constitution-part.md",
    "specs/104-events/spec.md",
    "specs/104-events/plan.md",
    "specs/104-events/tasks.md",
    "specs/104-events/checklist.md",
    "specs/105-recovery/constitution-part.md",
    "specs/105-recovery/spec.md",
    "specs/105-recovery/plan.md",
    "specs/105-recovery/tasks.md",
    "specs/105-recovery/checklist.md",
    "specs/106-host/constitution-part.md",
    "specs/106-host/spec.md",
    "specs/106-host/plan.md",
    "specs/106-host/tasks.md",
    "specs/106-host/checklist.md",
    "specs/107-setup/constitution-part.md",
    "specs/107-setup/spec.md",
    "specs/107-setup/plan.md",
    "specs/107-setup/tasks.md",
    "specs/107-setup/checklist.md",
    "specs/108-installer/constitution-part.md",
    "specs/108-installer/spec.md",
    "specs/108-installer/plan.md",
    "specs/108-installer/tasks.md",
    "specs/108-installer/checklist.md",
    "specs/109-mvp-proof/constitution-part.md",
    "specs/109-mvp-proof/spec.md",
    "specs/109-mvp-proof/plan.md",
    "specs/109-mvp-proof/tasks.md",
    "specs/109-mvp-proof/checklist.md",
    "specs/110-inventory/constitution-part.md",
    "specs/110-inventory/spec.md",
    "specs/110-inventory/plan.md",
    "specs/110-inventory/tasks.md",
    "specs/110-inventory/checklist.md",
    "specs/111-assurance/constitution-part.md",
    "specs/111-assurance/spec.md",
    "specs/111-assurance/plan.md",
    "specs/111-assurance/tasks.md",
    "specs/111-assurance/checklist.md",
    "specs/112-maintenance/constitution-part.md",
    "specs/112-maintenance/spec.md",
    "specs/112-maintenance/plan.md",
    "specs/112-maintenance/tasks.md",
    "specs/112-maintenance/checklist.md",
    "specs/113-rules/constitution-part.md",
    "specs/113-rules/spec.md",
    "specs/113-rules/plan.md",
    "specs/113-rules/tasks.md",
    "specs/113-rules/checklist.md",
    "specs/114-portal/constitution-part.md",
    "specs/114-portal/spec.md",
    "specs/114-portal/plan.md",
    "specs/114-portal/tasks.md",
    "specs/114-portal/checklist.md",
    "specs/115-distribution/constitution-part.md",
    "specs/115-distribution/spec.md",
    "specs/115-distribution/plan.md",
    "specs/115-distribution/tasks.md",
    "specs/115-distribution/checklist.md",
    "specs/116-integration/constitution-part.md",
    "specs/116-integration/spec.md",
    "specs/116-integration/plan.md",
    "specs/116-integration/tasks.md",
    "specs/116-integration/checklist.md",
    "specs/117-release/constitution-part.md",
    "specs/117-release/spec.md",
    "specs/117-release/plan.md",
    "specs/117-release/tasks.md",
    "specs/117-release/checklist.md",
    "AGENTS.md",
    "design/OpenWAF-specifications.md",
    "specs/acceptance.md",
    "specs/control-matrix.json",
    CROSSWALK,
)
PROFILES = {"managed-debian", "customer-host"}

# Agreed baselines. Change these only together with a recorded design change.
EXPECTED_STATEMENTS = 107
EXPECTED_STRATEGIES = 8
EXPECTED_WORK_ORDERS = 30
EXPECTED_ENTERPRISE_ACTIONS = 58
EXPECTED_BOUNDARY_ACTIONS = 37
EXPECTED_ACTION_DOMAIN_PAIRS = 212
EXPECTED_ISM = 19
EXPECTED_ORIGINAL_FAMILIES = 47

SECURITY_GATES = tuple(f"SEC-{n:02d}" for n in range(1, 7))
PORTAL_ORDERS = tuple(f"TASK-PORT-{n:02d}" for n in range(1, 7))
PORTAL_CASES = tuple(f"PORT-{n:02d}" for n in range(1, 8))

SKIP_DIRS = {".git", ".private", "node_modules", ".venv", "__pycache__", "bin", "obj", "artifacts"}

SENSITIVE = re.compile(
    r"(^|/)\.env($|\.(?!example$))"
    r"|(^|/)(secrets|site-local|evidence|backups|\.private|prompts)/"
    r"|\.(key|pfx|p12)$"
    r"|(^|/)id_(rsa|ecdsa|ed25519)$"
    r"|(^|/)(network-appliance-)?common-guidance\.md$"
    r"|(^|/)australian-control-map\.json$"
    r"|(^|/)OpenWAF-specifications\.zip$"
)
MUST_IGNORE = (".private/probe.md", "prompts/probe.md", "common-guidance.md",
               "network-appliance-common-guidance.md", "australian-control-map.json",
               ".env", ".env.local", "secrets/probe.key", "site-local/probe.yml",
               "evidence/probe.json", "backups/probe", "tests/probe.pfx",
               "design/network-appliance-common-guidance.md", "docs/common-guidance.md",
               "design/australian-control-map.json", "design/.private/probe.md", "docs/prompts/probe.md",
               "deploy/secrets/probe", "tests/evidence/probe.json", "deploy/site-local/probe.yml",
               "deploy/backups/probe", "tools/id_ed25519")
MUST_TRACK = ("AGENTS.md", "design/OpenWAF-specifications.md", "specs/control-matrix.json",
              "specs/acceptance.md", "design/OpenWAF-design.md", "artwork/logo.png",
              ".env.example", "tests/fixtures/public-test-certificate.pem",
              "tests/fixtures/example.json", "deploy/example.yml")


class Report:
    def __init__(self):
        self.errors, self.pending, self.notes = [], [], []

    def error(self, path, ident, reason):
        self.errors.append(f"{path}: {ident}: {reason}")


def read(root, rel):
    try:
        return (root / rel).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def walk(root):
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            yield (Path(folder) / name).relative_to(root).as_posix()


def exact_case_exists(root, rel):
    current = root
    for part in Path(rel).parts:
        if not current.is_dir() or part not in os.listdir(current):
            return False
        current = current / part
    return True


def check_layout(root, report):
    required = list(SHARED_FILES) + [f"specs/{f}/{n}" for f in FEATURES for n in FEATURE_FILES]
    for rel in required:
        if not exact_case_exists(root, rel):
            report.error(rel, "LAYOUT", "required file is missing (names are case-sensitive)")
        elif (root / rel).is_symlink():
            report.error(rel, "LAYOUT", "required file must not be a symbolic link")
        elif not read(root, rel).strip():
            report.error(rel, "LAYOUT", "required file is empty or not UTF-8")
    for rel in walk(root):
        name = rel.rsplit("/", 1)[-1]
        if name.lower() == "agents.md" and rel != "AGENTS.md":
            report.error(rel, "LAYOUT", "nested or duplicate agent instruction file")
        if rel in required:
            continue
        if name.lower() in {"acceptance.md", "control-matrix.json", "constitution-part.md", "spec.md"}:
            report.error(rel, "LAYOUT", "duplicate or nested copy of a supplied file")
        elif rel.startswith("specs/"):
            report.notes.append(f"extra file: {rel}")


# Markdown links ---------------------------------------------------------------

def strip_code(text):
    kept, fence = [], None
    for line in text.splitlines():
        marker = re.match(r"\s*(`{3,}|~{3,})", line)
        if fence:
            if marker and marker.group(1).startswith(fence):
                fence = None
            continue
        if marker:
            fence = marker.group(1)
            continue
        kept.append(re.sub(r"(`+)(?:(?!\1).)*\1", "", line))
    return "\n".join(kept)


def anchors(text):
    found = set(re.findall(r"""<a\s+(?:id|name)=["']([^"']+)["']""", text))
    seen = {}
    body = re.sub(r"(?ms)^\s*(```|~~~).*?^\s*\1[^\n]*$", "", text)
    for heading in re.findall(r"(?m)^#{1,6}\s+(.*?)\s*#*$", body):
        plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading).replace("`", "")
        slug = re.sub(r"[^\w\- ]", "", plain.lower()).replace(" ", "-")
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        found.add(f"{slug}-{count}" if count else slug)
    return found


def check_links(root, report):
    base = root.resolve()
    for rel in walk(root):
        if not rel.lower().endswith(".md"):
            continue
        text = strip_code(read(root, rel))
        targets = re.findall(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)", text)
        targets += re.findall(r"(?m)^\s{0,3}\[[^\]^]+\]:\s*<?([^\s>]+)", text)
        for target in targets:
            if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:|//", target):
                continue
            path, _, fragment = target.partition("#")
            path = unquote(path)
            if path.startswith("/"):
                report.error(rel, target, "link must be repository-relative")
                continue
            dest = Path(os.path.normpath(root / Path(rel).parent / path)) if path else root / rel
            try:
                inside = dest.relative_to(root).as_posix()
                dest.resolve().relative_to(base)
            except ValueError:
                report.error(rel, target, "link escapes the checkout")
                continue
            if inside != "." and not exact_case_exists(root, inside):
                report.error(rel, target, "link target is missing or differs in case")
            elif fragment and dest.suffix.lower() == ".md":
                if unquote(fragment) not in anchors(read(root, inside)):
                    report.error(rel, target, "link anchor does not exist")


# Specifications ---------------------------------------------------------------

def section(text, title):
    match = re.search(rf"(?ms)^## {re.escape(title)}\s*$(.*?)(?=^## |\Z)", text)
    return match.group(1) if match else ""


def table_rows(text):
    for line in text.splitlines():
        if line.startswith("|"):
            yield [cell.strip() for cell in line.strip().strip("|").split("|")]


def load_features(root, report):
    """Return declared requirements, cases and the text of every backlog."""
    requirements, cases, work_links, tasks = {}, {}, {}, {}
    for feature in FEATURES:
        number = feature[:3]
        spec_path = f"specs/{feature}/spec.md"
        spec = read(root, spec_path)
        for row in table_rows(section(spec, "Functional requirements")):
            if not re.fullmatch(r"FR-\d{3}-\d{2}", row[0]) or len(row) < 5:
                continue
            if row[0] in requirements:
                report.error(spec_path, row[0], "requirement declared more than once")
            if row[0][3:6] != number:
                report.error(spec_path, row[0], "requirement declared in the wrong feature")
            requirements[row[0]] = {
                "feature": feature,
                "cases": re.findall(r"[A-Z]+-\d{2}", row[3]),
                "work": re.findall(r"[A-Z]+-\d{2}", row[4]),
                "link": row[4],
            }
        for row in table_rows(section(spec, "Edge cases and acceptance")):
            if len(row) < 5 or not re.fullmatch(r"[A-Z]+-\d{2}", row[0]):
                continue
            if row[0] in cases:
                report.error(spec_path, row[0], "test case declared more than once")
            cases[row[0]] = {
                "feature": feature,
                "gate": row[1],
                "requirements": re.findall(r"FR-\d{3}-\d{2}", row[-1]),
            }
        for row in table_rows(section(spec, "Control acceptance links")):
            if len(row) == 4 and row[0].startswith("FR-"):
                work_links[row[1]] = {"feature": feature, "requirement": row[0],
                                      "test": row[2], "evidence": row[3]}
        tasks[feature] = read(root, f"specs/{feature}/tasks.md")
    return requirements, cases, work_links, tasks


def check_requirements(root, report, requirements, cases, tasks):
    original = [c for c, v in cases.items() if v["gate"].startswith(("P0", "P1"))]
    if len(original) != EXPECTED_ORIGINAL_FAMILIES:
        report.error("specs/*/spec.md", "BASELINE",
                     f"expected {EXPECTED_ORIGINAL_FAMILIES} original P0/P1 test families, found {len(original)}")
    report.notes.append(f"test families: {len(original)} original, "
                        f"{len(cases) - len(original)} supplemental feature checks")
    for ident, item in requirements.items():
        spec_path = f"specs/{item['feature']}/spec.md"
        if not item["cases"]:
            report.error(spec_path, ident, "requirement has no test case")
        for case in item["cases"]:
            if case not in cases:
                report.error(spec_path, ident, f"unknown test case {case}")
        implementing = "\n".join(line for line in tasks[item["feature"]].splitlines()
                                 if re.match(r"\s*- \[[ xX]\] T\d+", line))
        if ident not in implementing:
            report.error(f"specs/{item['feature']}/tasks.md", ident, "no implementation task references it")
    for case, item in cases.items():
        if not item["requirements"]:
            report.error(f"specs/{item['feature']}/spec.md", case, "test case names no requirement")
    for rel in walk(root):
        if rel.startswith("specs/") and rel.endswith(".md"):
            for ident in sorted(set(re.findall(r"\bFR-\d{3}-\d{2}\b", read(root, rel))) - set(requirements)):
                report.error(rel, ident, "unknown requirement")


def check_inherited(root, report, requirements):
    try:
        orders = json.loads(read(root, "specs/control-matrix.json"))["workOrders"]
    except (ValueError, KeyError, TypeError):
        return  # check_matrix reports the unreadable matrix.
    for ident, item in requirements.items():
        if item["feature"] not in INHERITING:
            continue
        source, title, columns, link = INHERITING[item["feature"]]
        if link not in item["link"]:
            report.error(f"specs/{item['feature']}/spec.md", ident, "does not link the control crosswalk")
        rows = [row for row in table_rows(section(read(root, source), title))
                if len(row) == columns and row[0] == ident]
        if not rows:
            report.error(source, ident, "no inherited control row")
        for row in rows:
            if [row[1]] != item["cases"]:
                report.error(source, ident, "case differs from the specification")
            inherited = row[-1].split()
            if not inherited:
                report.error(source, ident, "no inherited work order")
            for order in inherited:
                if order not in orders:
                    report.error(source, ident, f"unknown work order {order}")


def check_backlogs(report, cases, tasks):
    for feature, text in tasks.items():
        path = f"specs/{feature}/tasks.md"
        ids = re.findall(r"(?m)^\s*- \[[ xX]\] (T\d+)\b", text)
        if not ids:
            report.error(path, "TASKS", "no tasks declared")
        for ident in sorted({i for i in ids if ids.count(i) > 1}):
            report.error(path, ident, "duplicate task identifier in this backlog")
        for gate in SECURITY_GATES:
            if not re.search(rf"(?m)^\s*- \[[ xX]\] T\d+ {gate}\b", text):
                report.error(path, gate, "security gate task is missing")
        for line in re.findall(r"(?m)^\s*- \[[ xX]\] T\d+ \[US\d\] Write failing assertions.*$", text):
            for case in re.findall(r"`([A-Z]+-\d{2})`", line):
                if case not in cases:
                    report.error(path, case, "task references an unknown test case")
    admin = tasks["003-administration"]
    for ident in PORTAL_ORDERS:
        if not re.search(rf"(?m)^\| {ident} \|", admin):
            report.error("specs/003-administration/tasks.md", ident, "portal work order is missing")
    for ident in PORTAL_CASES:
        if not re.search(rf"(?m)^\| {ident} \| P[01] \|", admin) or ident not in cases:
            report.error("specs/003-administration/tasks.md", ident, "portal case is missing")


# Control matrix ---------------------------------------------------------------

def reject_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def find_cycle(graph):
    state = {}

    def visit(node, trail):
        state[node] = 1
        for nxt in graph.get(node, []):
            if state.get(nxt) == 1:
                return trail[trail.index(nxt):] + [nxt]
            if nxt in graph and nxt not in state:
                found = visit(nxt, trail + [nxt])
                if found:
                    return found
        state[node] = 2
        return None

    for start in graph:
        if start not in state:
            found = visit(start, [start])
            if found:
                return found
    return None


def check_matrix(root, report, requirements, cases, work_links, tasks):
    path = "specs/control-matrix.json"
    try:
        data = json.loads(read(root, path), object_pairs_hook=reject_duplicates)
        statements, orders = data["statements"], data["workOrders"]
        assignments, classes = data["assignments"], data["assetClasses"]
        actions, ism = data["enterpriseIT"], data["selectedISM"]
        profiles = data["profiles"]
    except (ValueError, KeyError, TypeError) as exc:
        report.error(path, "JSON", f"cannot load matrix: {exc}")
        return

    def expect(label, actual, wanted):
        if actual != wanted:
            report.error(path, label, f"expected {wanted}, found {actual}")

    if sorted(profiles) != sorted(PROFILES) or set(assignments) != PROFILES:
        report.error(path, "profiles", f"profiles and assignments must be exactly {sorted(PROFILES)}")
    expect("statements", len(statements), EXPECTED_STATEMENTS)
    expect("strategies", len({s["strategy"] for s in statements.values()}), EXPECTED_STRATEGIES)
    expect("workOrders", len(orders), EXPECTED_WORK_ORDERS)
    expect("enterpriseIT", len(actions), EXPECTED_ENTERPRISE_ACTIONS)
    expect("boundary actions", sum("Boundary services" in a["domainReviews"] for a in actions.values()),
           EXPECTED_BOUNDARY_ACTIONS)
    expect("action and domain pairs", sum(len(a["domainReviews"]) for a in actions.values()),
           EXPECTED_ACTION_DOMAIN_PAIRS)
    expect("selectedISM", len(ism), EXPECTED_ISM)

    # Statement numbering is contiguous in each strategy, so a swapped ID shows.
    groups = {}
    for ident, item in statements.items():
        match = re.fullmatch(r"(E8-ML2-[A-Z]+)-(\d{2})", ident)
        if not match or int(match.group(2)) != item["position"]:
            report.error(path, ident, "identifier does not match its position")
        else:
            groups.setdefault(match.group(1), []).append(item["position"])
    for prefix, positions in groups.items():
        for missing in sorted(set(range(1, max(positions) + 1)) - set(positions)):
            report.error(path, f"{prefix}-{missing:02d}", "statement is missing from the catalogue")

    for profile, by_class in assignments.items():
        assigned = set().union(*(set(v) for v in by_class.values())) if by_class else set()
        for ident in sorted(set(statements) - assigned):
            report.error(path, ident, f"not assigned in profile {profile}")
        for ident in sorted(assigned - set(statements)):
            report.error(path, ident, f"unknown statement assigned in profile {profile}")
        for name in sorted(set(by_class) - set(classes)):
            report.error(path, name, f"unknown asset class in profile {profile}")

    for ident, item in statements.items():
        for order in item["work"]:
            if order not in orders:
                report.error(path, ident, f"unknown work order {order}")
        known = [orders[o] for o in item["work"] if o in orders]
        if not known:
            report.error(path, ident, "statement has no work order")
        for field, source in (("requirements", "requirement"), ("tests", "test"), ("evidence", "evidence")):
            if set(item[field]) != {o[source] for o in known}:
                report.error(path, ident, f"{field} do not match its work orders")

    for ident, order in orders.items():
        for dep in order["dependsOn"]:
            if dep not in orders:
                report.error(path, ident, f"dependency {dep} does not exist")
        feature, requirement = order["feature"], order["requirement"]
        if feature not in FEATURES:
            report.error(path, ident, f"unknown feature {feature}")
            continue
        if requirements.get(requirement, {}).get("feature") != feature:
            report.error(path, ident, f"unknown requirement {requirement} for {feature}")
        elif ident not in requirements[requirement]["work"]:
            report.error(f"specs/{feature}/spec.md", ident, f"not listed as control work of {requirement}")
        if order["test"] != f"TEST-{ident}":
            report.error(path, ident, f"unexpected test reference {order['test']}")
        link = work_links.get(ident)
        if link != {k: order[k] for k in ("feature", "requirement", "test", "evidence")}:
            report.error(f"specs/{feature}/spec.md", ident, "control acceptance link is missing or differs")
        backlog, where = tasks[feature], f"specs/{feature}/tasks.md"
        if f"### {ident} ·" not in backlog:
            report.error(where, ident, "work order heading is missing")
            continue
        block = re.split(r"(?m)^##+ ", backlog.split(f"### {ident} ·", 1)[1])[0]
        header = re.search(r"(?m)^(FR-\d{3}-\d{2}) · .*? · Depends on (.*)$", block)
        if not header:
            report.error(where, ident, "requirement and dependency line is missing")
        else:
            if header.group(1) != requirement:
                report.error(where, ident, "requirement differs from the matrix")
            if set(re.findall(r"`([A-Z]+-\d{2})`", header.group(2))) != set(order["dependsOn"]):
                report.error(where, ident, "dependencies differ from the matrix")
        refs = re.search(r"(?m)^\*\*Statement references\*\* — (.*)$", block)
        listed = set(re.findall(r"`([^`]+)`", refs.group(1))) if refs else set()
        mapped = {s for s, item in statements.items() if ident in item["work"]}
        for statement in sorted(listed ^ mapped):
            report.error(where, ident, f"statement reference {statement} differs from the matrix")
        if not re.search(rf"(?m)^\s*- \[[ xX]\] T\d+ .*\b{order['test']}\b", block):
            report.error(where, ident, f"no verification task for {order['test']}")

    cycle = find_cycle({k: v["dependsOn"] for k, v in orders.items()})
    if cycle:
        report.error(path, cycle[0], "dependency cycle " + " -> ".join(cycle))

    for requirement, item in requirements.items():
        for order in item["work"]:
            if orders.get(order, {}).get("requirement") != requirement:
                report.error(f"specs/{item['feature']}/spec.md", requirement,
                             f"control work {order} does not match the matrix")

    for ident, item in list(actions.items()) + list(ism.items()):
        if item["coordinator"] not in FEATURES:
            report.error(path, ident, f"unknown coordinator {item['coordinator']}")
        for requirement in item["linkedRequirements"]:
            if requirement not in requirements:
                report.error(path, ident, f"unknown requirement {requirement}")
        for case in item["supportingCases"]:
            if case not in cases:
                report.error(path, ident, f"unknown test case {case}")
        for asset in item.get("assets", []):
            if asset not in classes:
                report.error(path, ident, f"unknown asset class {asset}")


# Publication boundary ---------------------------------------------------------

def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=False)


def check_publication(root, report):
    if not (root / ".git").exists():
        report.pending.append("Git checks skipped: not a Git checkout")
        return
    tracked = git(root, "ls-files", "-z")
    untracked = git(root, "ls-files", "-z", "--others", "--exclude-standard")
    if tracked.returncode or untracked.returncode:
        report.error(".git", "GIT", "git ls-files failed")
        return
    for rel in filter(None, (tracked.stdout + untracked.stdout).split("\0")):
        if SENSITIVE.search(rel):
            report.error(rel, "SENSITIVE", "sensitive path is tracked or not ignored")

    def ignored(rel):
        # --no-index applies the rules even to paths already in the index.
        return git(root, "check-ignore", "-q", "--no-index", rel).returncode == 0

    for rel in MUST_IGNORE:
        if not ignored(rel):
            report.error(".gitignore", rel, "private path is not ignored")
    public = [r for r in walk(root) if r.startswith(("specs/", "design/", "artwork/", "docs/"))]
    for rel in sorted(set(public) | set(MUST_TRACK)):
        if ignored(rel):
            report.error(rel, "IGNORED", "public file is unexpectedly ignored")


# Pending inputs and instruction coverage --------------------------------------

def check_pending(root, report):
    for rel in ("design/OpenWAF-design.md", "design/OpenWAF-implementation-plan.md"):
        if not (root / rel).is_file():
            report.pending.append(f"{rel} is not supplied")
    logo = root / "artwork/logo.png"
    if not logo.is_file():
        report.pending.append("artwork/logo.png is not supplied; branding and palette are unverified")
        return
    head = logo.read_bytes()[:24]
    valid = len(head) == 24 and head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR"
    width, height = (int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")) if valid else (0, 0)
    if not valid or width <= 0 or width != height:
        report.error("artwork/logo.png", "LOGO", "must be a PNG with equal, positive width and height")


def check_instructions(root, report):
    text = read(root, "AGENTS.md")
    wanted = [f"specs/{f}/spec.md" for f in FEATURES] + list(PORTAL_ORDERS)
    wanted += [f"PORT-{n:02d}" for n in range(1, 8)] + list(SECURITY_GATES)
    absent = [item for item in wanted if item not in text]
    if absent:
        report.notes.append("root AGENTS.md does not mention: " + ", ".join(absent))


# Artwork and constitution amendments ------------------------------------------

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}
ARTWORK_NOTICE = "artwork/NOTICE.md"
CONSTITUTION = ".specify/memory/constitution.md"
ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def tracked_artwork(root):
    """Image files tracked under artwork/. Without a Git checkout, the files present."""
    if (root / ".git").exists():
        listed = git(root, "ls-files", "-z", "--", "artwork")
        if listed.returncode == 0:
            return [r for r in listed.stdout.split("\0") if r and Path(r).suffix.lower() in IMAGE_SUFFIXES]
    return [r for r in walk(root) if r.startswith("artwork/") and Path(r).suffix.lower() in IMAGE_SUFFIXES]


def check_artwork_notice(root, report):
    images = tracked_artwork(root)
    if not images:
        return
    if not exact_case_exists(root, ARTWORK_NOTICE):
        report.error(ARTWORK_NOTICE, "NOTICE",
                     f"images are tracked under artwork/ ({len(images)} files) but the notice file is missing")
    elif not read(root, ARTWORK_NOTICE).strip():
        report.error(ARTWORK_NOTICE, "NOTICE", "notice file is empty while images are tracked under artwork/")


def approved(text):
    """True when the Approval section has an owner row with an ISO date and a decision."""
    rows = list(table_rows(section(text, "Approval")))
    if not rows:
        return False
    for row in rows[1:]:
        if len(row) < 3 or set("".join(row)) <= {"-", " ", ":"}:
            continue
        if "owner" not in row[0].lower():
            continue
        cells = [c for c in row[1:] if c and c not in {"-", "—"}]
        if any(ISO_DATE.fullmatch(c) for c in cells) and len(cells) >= 2:
            return True
    return False


def check_constitution_amendments(root, report):
    match = re.search(r"\*\*Version\*\*:\s*(\d+\.\d+\.\d+)", read(root, CONSTITUTION))
    if not match:
        report.error(CONSTITUTION, "VERSION", "constitution version line is missing")
        return
    version = match.group(1)
    found = [rel for rel in walk(root)
             if rel.startswith("design/constitution-amendment-") and rel.endswith(".md")
             and re.search(rf"(?i)applied as constitution {re.escape(version)}\b", read(root, rel))]
    if not found:
        report.error(CONSTITUTION, version, "no amendment file records this version as applied")
    elif not any(approved(read(root, rel)) for rel in found):
        report.error(CONSTITUTION, version,
                     "no amendment for this version has a filled approval table "
                     "(owner row with a decision and an ISO date)")


def verify(root):
    root = Path(root).resolve()
    report = Report()
    check_layout(root, report)
    check_links(root, report)
    requirements, cases, work_links, tasks = load_features(root, report)
    check_requirements(root, report, requirements, cases, tasks)
    check_inherited(root, report, requirements)
    check_backlogs(report, cases, tasks)
    check_matrix(root, report, requirements, cases, work_links, tasks)
    check_publication(root, report)
    check_pending(root, report)
    check_instructions(root, report)
    check_artwork_notice(root, report)
    check_constitution_amendments(root, report)
    return report


def main():
    report = verify(Path(__file__).resolve().parent.parent)
    for label, lines in (("NOTE", report.notes), ("PENDING", report.pending), ("ERROR", report.errors)):
        for line in lines:
            print(f"{label}: {line}")
    print(f"Repository checks: {'FAILED' if report.errors else 'passed'} "
          f"({len(report.errors)} errors, {len(report.pending)} pending inputs)")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
