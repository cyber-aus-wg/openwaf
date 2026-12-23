"""Compare the access path register with the management proxy's routes."""
import re

LOCATION = re.compile(r"^\s*location\s+((?:=|~\*?|\^~)\s+)?(\S+)\s*\{", re.MULTILINE)
# Reachable without a session, and only because the register says why.
UNAUTHENTICATED = {"/auth/", "= /internal/authz"}
TWO_FACTOR = ("password+webauthn-user-verification", "two_factor")


def locations(proxy):
    """Map each location to whether it switches authentication off."""
    text = re.sub(r"#.*", "", proxy)
    found = {}
    for match in LOCATION.finditer(text):
        depth, position = 1, match.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(text[position], 0)
            position += 1
        name = f"{(match.group(1) or '').strip()} {match.group(2)}".strip()
        found[name] = "auth_request off" in text[match.end():position]
    return found


def check(register, proxy):
    """Return the defects; an empty list means declared and shipped paths agree."""
    routes, declared, findings = locations(proxy), set(), []
    for path in register["paths"]:
        declared.update(path["routes"])
        if any(not path.get(key) for key in ("mfa", "assurance", "enforcement")):
            findings.append(f"NO_POLICY {path['id']}")
        elif path["userClass"] == "administrator" and (path["mfa"], path["assurance"]) != TWO_FACTOR:
            findings.append(f"WEAK_ASSURANCE {path['id']}")
    findings += [f"UNDECLARED_ROUTE {route}" for route in routes.keys() - declared]
    findings += [f"MISSING_ROUTE {route}" for route in declared - routes.keys()]
    findings += [f"UNPROTECTED_ROUTE {route}" for route, off in routes.items()
                 if off and route not in UNAUTHENTICATED]
    return sorted(findings)
