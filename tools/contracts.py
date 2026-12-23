#!/usr/bin/env python3
"""Validate a shared contract document: its schema, then the rules a schema cannot express.

    tools/contracts.py <contract> <document.json> [context.json]

Prints reason codes. Exit 0 accepted, 1 rejected, 2 the check could not run.
Context carries what was observed independently of the document (current
revision, clock, installed digests). A rule that needs absent context is not
applied, so a caller making an acceptance decision must supply it.
"""
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

import jsonschema

ROOT = Path(__file__).resolve().parent.parent
VERSION = "1.0.0"
SCHEMAS = {
    "deployment": "deployment.schema.json",
    "asset": "asset.schema.json",
    "network-matrix": "network-matrix.schema.json",
    "site": "site.schema.json",
    "waf-policy": "waf-policy.schema.json",
    "policy-validation": "policy-validation.schema.json",
    "access-grant": "access-grant.schema.json",
    "portal-entry": "portal-entry.schema.json",
    "event": "event.schema.json",
    "release-manifest": "release-manifest.schema.json",
    "recovery-set": "recovery-set.json",
    "verification-result": "verification-result.schema.json",
    "activation-request": "activation-request.schema.json",
    "activation-result": "activation-result.schema.json",
    "activation-status": "activation-status.schema.json",
}
RECOVERY_KINDS = {"configuration", "policy", "identity-users", "identity-database",
                  "application-state", "permissions", "release", "documents"}


def duplicated(values):
    return any(count > 1 for count in Counter(values).values())


def moment(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ")


def rules_digest(rules):
    canonical = json.dumps(rules, sort_keys=True, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(canonical.encode()).hexdigest()


def deployment(doc, ctx):
    services = [s["id"] for s in doc["services"]]
    if duplicated(services):
        yield "DUPLICATE_ID"
    if any(b["service"] not in services for b in doc["bindings"]):
        yield "UNKNOWN_SERVICE"
    if any(b["address"] in ("0.0.0.0", "::", "*") for b in doc["bindings"]):
        yield "WILDCARD_BINDING"
    if "observedListeners" in ctx:
        key = lambda item: (item["address"], item["port"], item["protocol"])
        if {key(o) for o in ctx["observedListeners"]} - {key(b) for b in doc["bindings"]}:
            yield "UNEXPECTED_BINDING"


def asset(doc, ctx):
    if duplicated(c["id"] for c in doc["components"]):
        yield "DUPLICATE_ID"
        return
    release = ctx.get("releaseDigests")
    if release is not None:
        for item in doc["components"]:
            if item["id"] not in release:
                yield "UNEXPECTED_COMPONENT"
            elif item.get("digest") != release[item["id"]]:
                yield "DIGEST_MISMATCH"


def network_matrix(doc, ctx):
    paths = doc["paths"]
    if duplicated((p["id"], p["family"]) for p in paths):
        yield "DUPLICATE_ID"
    for ident in {p["id"] for p in paths}:
        families = {p["family"] for p in paths if p["id"] == ident}
        if families != {"local"} and families != {"ipv4", "ipv6"}:
            yield "MISSING_FAMILY"
    if any(p["expected"] == "allow" and not p["bound"] for p in paths):
        yield "UNBOUND_PERMISSION"


def site(doc, ctx):
    sites = doc["sites"]
    if duplicated(s["id"] for s in sites):
        yield "DUPLICATE_ID"
    if duplicated(s["hostname"].lower().rstrip(".") for s in sites):
        yield "DUPLICATE_HOSTNAME"
    if "activeRevision" in ctx and doc["expectedActiveRevision"] != ctx["activeRevision"]:
        yield "STALE_REVISION"
    names = ctx.get("originNames", {})
    if any(s["id"] in names and s["origin"]["expectedName"] not in names[s["id"]] for s in sites):
        yield "ORIGIN_TRUST_MISMATCH"


def waf_policy(doc, ctx):
    if duplicated(r["id"] for r in doc["rules"]):
        yield "DUPLICATE_ID"
    if rules_digest(doc["rules"]) != doc["digest"]:
        yield "DIGEST_MISMATCH"
    if "now" in ctx and any(x["expiresAt"] <= ctx["now"] for x in doc["exceptions"]):
        yield "EXCEPTION_EXPIRED"


def policy_validation(doc, ctx):
    if "activeDigest" in ctx and doc["expectedActiveDigest"] != ctx["activeDigest"]:
        yield "REVISION_MISMATCH"
    if doc["result"] == "rejected" and doc["effectiveDigest"] != doc["expectedActiveDigest"]:
        yield "ACTIVE_CHANGED"


def access_grant(doc, ctx):
    if doc["actor"] == doc["approver"]:
        yield "SELF_APPROVED"
    if doc["revokedAt"] or doc["grant"] in ctx.get("revoked", []):
        yield "REVOKED"
    if "actor" in ctx and ctx["actor"] != doc["actor"]:
        yield "ACTOR_MISMATCH"
    if "now" in ctx:
        now = moment(ctx["now"])
        if moment(doc["expiresAt"]) <= now:
            yield "EXPIRED"
        if now - moment(doc["lastUsedAt"]) > timedelta(days=45):
            yield "IDLE"
        if now - moment(doc["revalidatedAt"]) > timedelta(days=365):
            yield "REVALIDATION_OVERDUE"


def portal_entry(doc, ctx):
    if duplicated(e["componentId"] for e in doc["entries"]):
        yield "DUPLICATE_ID"
    for entry in doc["entries"]:
        for link, local_allowed in ((entry["destination"], True), (entry["upstream"], False)):
            parts = urlsplit(link)
            secret = re.compile("token|secret|password|key", re.IGNORECASE)
            if parts.username or parts.password or any(secret.search(k) for k, _ in parse_qsl(parts.query)):
                yield "SECRET_BEARING"
                continue
            local = bool(re.fullmatch(r"/(?!/)[A-Za-z0-9._~/-]*", link))
            if not (parts.scheme == "https" and parts.hostname) and not (local_allowed and local):
                yield "UNSAFE_LINK"


def event(doc, ctx):
    ids = [e["eventId"] for e in doc["events"]]
    if duplicated(ids):
        yield "DUPLICATE_ID"
    if set(ctx.get("expectedEventIds", [])) - set(ids):
        yield "MISSING_EVENT"
    if "deadline" in ctx and any(e["time"] > ctx["deadline"] for e in doc["events"]):
        yield "LATE_EVENT"


def release_manifest(doc, ctx):
    components = doc["components"]
    if duplicated(c["id"] for c in components):
        yield "DUPLICATE_ID"
    if any("image" in c and not c["image"].endswith("@" + c["digest"]) for c in components):
        yield "DIGEST_MISMATCH"
    if "platform" in ctx and ctx["platform"] != doc["platform"]:
        yield "WRONG_PLATFORM"
    if "installed" in ctx and ctx["installed"] != {c["id"]: c["digest"] for c in components}:
        yield "DIGEST_MISMATCH"


def recovery_set(doc, ctx):
    kinds = [m["kind"] for m in doc["members"]]
    if duplicated(kinds):
        yield "DUPLICATE_ID"
    if RECOVERY_KINDS - set(kinds) or not all(m["consistent"] for m in doc["members"]):
        yield "INCOMPLETE_SET"
    if "latestRevocationAt" in ctx and doc["revocationsAsOf"] < ctx["latestRevocationAt"]:
        yield "STALE_REVOCATIONS"


def verification_result(doc, ctx):
    denial = doc["expected"] == "deny"
    if denial and (doc["originReceipts"] or 0) > 0:
        if doc["verdict"] != "Failed":
            yield "FORBIDDEN_RECEIPT"
        return
    if doc["verdict"] != "Passed":
        return
    supported = doc["windowComplete"] and doc["actual"] == doc["expected"]
    if denial:
        supported = (supported and doc["ruleId"] is not None and doc["dispatched"] is False
                     and doc["originReceipts"] == 0 and doc["invocations"] == 0
                     and doc["stateBefore"] == doc["stateAfter"])
    else:
        supported = (supported and doc["dispatched"] is True
                     and doc["originReceipts"] == 1 and doc["invocations"] == 1)
    if not supported:
        yield "UNSUPPORTED_PASS"


def activation_request(doc, ctx):
    if "activeRevision" in ctx and doc["expectedActiveRevision"] != ctx["activeRevision"]:
        yield "STALE_REVISION"


def activation_result(doc, ctx):
    if (doc["state"] == "applied") != (not doc["codes"]):
        yield "CONTRADICTORY_RESULT"


def activation_status(doc, ctx):
    if duplicated(p["name"] for p in doc["policies"]):
        yield "DUPLICATE_ID"
    active = doc["activeSite"]
    if active is None:
        return
    # A site document may carry references only; anything else there is not published.
    if check("site", active, {}) or any(
            not re.fullmatch(r"secret:trust/[a-z0-9][a-z0-9._-]{0,63}", s["origin"]["trustRef"])
            for s in active["sites"]):
        yield "SITE_INVALID"
    elif active["revision"] != doc["activeRevision"]:
        yield "REVISION_MISMATCH"


def check(contract, document, context):
    """Return the sorted reason codes; an empty list means accepted."""
    schema = json.loads((ROOT / "schemas" / SCHEMAS[contract]).read_text(encoding="utf-8"))
    if not isinstance(document, dict) or document.get("schemaVersion") != VERSION:
        return ["UNSUPPORTED_VERSION"]
    if any(jsonschema.Draft202012Validator(schema).iter_errors(document)):
        return ["SCHEMA"]
    rule = globals()[contract.replace("-", "_")]
    return sorted(set(rule(document, context)))


def main(argv):
    try:
        contract, path, *rest = argv
        document = json.loads(Path(path).read_text(encoding="utf-8"))
        context = json.loads(Path(rest[0]).read_text(encoding="utf-8")) if rest else {}
        codes = check(contract, document, context)
    except (ValueError, KeyError, OSError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print("accepted" if not codes else "rejected: " + " ".join(codes))
    return 1 if codes else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
