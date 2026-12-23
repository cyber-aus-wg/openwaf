"""Composition of upstream rules with local policy (FR-008-06, RULE-06).

    compose(collection, sites, now) -> {"ok", "reasons", "notices", "sites"}

collection is {"version", "ruleIds"}. sites is a list of {"doc": site document, "localRules": [...]}
where each local rule is {"id", "text"}. Local content is rendered from the site document and its
local rules only, so it does not depend on the provider collection: its digest is the same before and
after a collection is replaced. The upstream text is a header that names the collection version.

A composition is refused as a whole, with "sites" empty, when any reason is present:
  ORPHANED_EXCLUSION   an exclusion names a rule the collection does not contain
  COLLISION            a local rule ID is an upstream ID, or two local rules share an ID
  BLOCKING_PROTECTED   an exclusion targets the blocking evaluation range (949000 to 949999)
  BLOCKING_MISSING     the collection does not contain the blocking evaluation rule 949110
  UNSUPPORTED_DIRECTIVE a local rule changes the engine or includes other files
An expired exclusion is never refused, nor applied: its time gate is rendered and EXCLUSION_EXPIRED is a notice.
"""
import hashlib
import re
from calendar import timegm
from time import strptime

BLOCKING_RANGE = range(949000, 950000)
BLOCKING_RULE = 949110
UNSUPPORTED = re.compile(r"SecRuleEngine|ctl:ruleEngine|\bInclude\b|SecRuleRemoveById|ctl:ruleRemoveTargetById")


def epoch(text):
    return timegm(strptime(text, "%Y-%m-%dT%H:%M:%SZ"))


def compose(collection, sites, now):
    ids = set(collection["ruleIds"])
    reasons, notices, rendered = set(), [], {}
    if BLOCKING_RULE not in ids:
        reasons.add("BLOCKING_MISSING")
    local_ids = {}
    now_epoch = epoch(now)
    for entry in sites:
        doc, local_rules = entry["doc"], entry["localRules"]
        for rule in local_rules:
            if rule["id"] in ids or rule["id"] in local_ids:
                reasons.add("COLLISION")
            local_ids[rule["id"]] = doc["site"]
            if UNSUPPORTED.search(rule["text"]):
                reasons.add("UNSUPPORTED_DIRECTIVE")
        lines = []
        for index, exclusion in enumerate(doc["exclusions"]):
            rule_id = exclusion["ruleId"]
            if rule_id in BLOCKING_RANGE:
                reasons.add("BLOCKING_PROTECTED")
            if rule_id not in ids:
                reasons.add("ORPHANED_EXCLUSION")
            until = epoch(exclusion["expiresAt"])
            if until <= now_epoch:
                notices.append(f"EXCLUSION_EXPIRED:{exclusion['id']}")
            lines.append(f"# exclusion {exclusion['id']} owner {exclusion['owner']} expiresAt {exclusion['expiresAt']}")
            lines.append(f'SecRule TIME_EPOCH "@lt {until}" "id:{9900000 + index},phase:1,pass,nolog,chain"')
            lines.append(f'    SecRule REQUEST_FILENAME "@streq {exclusion["path"]}" "ctl:ruleRemoveById={rule_id}"')
        for rule in local_rules:
            lines.append(rule["text"])
        local = "\n".join(lines) + "\n"
        rendered[doc["site"]] = {
            "local": local,
            "localDigest": "sha256:" + hashlib.sha256(local.encode()).hexdigest(),
            "upstream": f"# collection {collection['version']} rules {len(ids)}\n",
        }
    notices = sorted(set(notices))
    if reasons:
        return {"ok": False, "reasons": sorted(reasons), "notices": notices, "sites": {}}
    for site in rendered.values():
        site["text"] = site["upstream"] + site["local"]
    return {"ok": True, "reasons": [], "notices": notices, "sites": rendered}
