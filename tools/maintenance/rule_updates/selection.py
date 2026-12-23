"""Release selection for rule updates (FR-008-02, RULE-02).

    select(catalogue, settings, now) -> {"selected", "reasons", "notices", "excluded"}

Pure: it reads the catalogue and settings it is given and makes no network or disk call. The
reason codes are the shared ones in tests/fixtures/rule-updates/expected-reasons.json.

Rules, in order:
  1. Settings that the .NET validator refuses (CURRENT_NOT_APPROVED, AUTOMATIC_NOT_STABLE,
     UNAPPROVED_LINE) end the decision with that reason.
  2. Two different records for one version are AMBIGUOUS_RELEASE. Identical records are one release.
  3. Every other release is excluded with one reason: DRAFT, PREVIEW, END_OF_SUPPORT,
     OTHER_BRANCH (Stable only), UNSUPPORTED_ENGINE. Nothing is excluded silently.
  4. Among the rest the highest version is selected; lower ones are OLDER_PATCH.
  5. If the approved line has ended, the reason is END_OF_SUPPORT and no migration notice is
     given. Otherwise, with nothing eligible, the reason is NO_ELIGIBLE_RELEASE.
  6. On Stable a newer stable release on another branch raises MIGRATION_REQUIRED. It is never
     selected automatically.
"""
import re

PATCH = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:-rc\d+)?$")


def version_key(version):
    major, minor, patch = PATCH.match(version).groups()
    return int(major), int(minor), int(patch)


def branch_of(version):
    major, minor, _ = version_key(version)
    return f"{major}.{minor}"


def engine_key(text):
    return tuple(int(part) for part in text.split("."))


def date_of(text):
    return text[:10]


def decide(reasons, notices=(), selected=None, excluded=None):
    return {"selected": selected, "reasons": sorted(set(reasons)), "notices": sorted(set(notices)),
            "excluded": dict(sorted((excluded or {}).items()))}


def select(catalogue, settings, now):
    if settings["channel"] == "Current" and not settings["compatibilityApproved"]:
        return decide(["CURRENT_NOT_APPROVED"])
    if settings["channel"] == "Current" and settings["activation"] == "automatic":
        return decide(["AUTOMATIC_NOT_STABLE"])
    if settings["approvedLine"] != "4.25":
        return decide(["UNAPPROVED_LINE"])

    unique = {}
    for release in catalogue["releases"]:
        seen = unique.get(release["version"])
        if seen is not None and seen != release:
            return decide(["AMBIGUOUS_RELEASE"])
        unique.setdefault(release["version"], release)

    branches = {b["branch"]: b for b in catalogue["branches"]}
    stable_channel = settings["channel"] == "Stable"
    approved = settings["approvedLine"]
    ended = {name for name, b in branches.items() if b.get("supportUntil") and date_of(now) > b["supportUntil"]}
    approved_ended = approved in ended

    excluded, eligible = {}, []
    for version, release in unique.items():
        branch = branch_of(version)
        if release["state"] == "draft":
            excluded[version] = "DRAFT"
        elif release["state"] == "preview":
            excluded[version] = "PREVIEW"
        elif branch in ended:
            excluded[version] = "END_OF_SUPPORT"
        elif stable_channel and branch != approved:
            excluded[version] = "OTHER_BRANCH"
        elif engine_key(release["engineMinimum"]) > engine_key(settings["engine"]):
            excluded[version] = "UNSUPPORTED_ENGINE"
        else:
            eligible.append(version)

    notices = []
    if stable_channel and not approved_ended:
        newer = [v for v, r in unique.items() if r["state"] == "stable" and branch_of(v) != approved
                 and branch_of(v) not in ended]
        if newer:
            best = max(newer, key=version_key)
            if not eligible or version_key(best) > version_key(max(eligible, key=version_key)):
                notices.append(f"MIGRATION_REQUIRED:{best}")

    if not eligible:
        return decide(["END_OF_SUPPORT" if approved_ended else "NO_ELIGIBLE_RELEASE"], notices, None, excluded)

    selected = max(eligible, key=version_key)
    for version in eligible:
        if version != selected:
            excluded[version] = "OLDER_PATCH"
    return decide([], notices, selected, excluded)
