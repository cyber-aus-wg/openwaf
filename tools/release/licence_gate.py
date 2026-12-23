#!/usr/bin/env python3
"""Licence check over the SBOM of every shipped image digest (H-05, FR-005-09).

    licence_gate.py GATE_INPUT.json

GATE_INPUT.json holds `allow` (SPDX identifiers the repository accepts),
`notices` (the text of THIRD-PARTY-NOTICES.md), `sources` (exact source references
keyed by `name@version`) and `sboms`, a list of {ref, spdx}. A missing SBOM is an
error. A component fails when it has no licence, an unrecognised or disallowed
licence (every alternative of an expression must be allowed), no line in the
notices file, or an AGPL licence without a source reference for that exact version.

Exit 0 promote, 1 blocked, 2 the input could not be read. It is not legal advice;
the legal review of the disclaimer and of Grafana's distribution stays with a person.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NOT_ASSERTED = ("NOASSERTION", "NONE", "")
OPERATORS = {"AND", "OR", "WITH"}


def _tokens(expression):
    return re.findall(r"\(|\)|[A-Za-z0-9.+_-]+", expression)


def identifiers(expression):
    """Every licence identifier an SPDX expression names. A WITH exception is not a licence."""
    found, previous = [], None
    for token in _tokens(expression):
        if token not in OPERATORS and token not in "()" and previous != "WITH":
            found.append(token)
        previous = token
    return found


def acceptable(expression, allow):
    """(ok, problems). AND needs every part acceptable; OR needs one; WITH needs its exception allowed too.

    A problem is (reason, licence). Text that does not parse is an unrecognised licence.
    """
    tokens = _tokens(expression)
    position = [0]

    def peek():
        return tokens[position[0]] if position[0] < len(tokens) else None

    def take():
        token = peek()
        position[0] += 1
        return token

    def factor():
        token = take()
        if token == "(":
            value = expr()
            if take() != ")":
                raise ValueError("unbalanced parenthesis")
            return value
        if token is None or token in OPERATORS or token == ")":
            raise ValueError("unexpected token")
        problems = []
        if token.startswith("LicenseRef-"):
            problems.append(("LICENCE_UNRECOGNISED", token))
        elif token not in allow:
            problems.append(("LICENCE_NOT_ALLOWED", token))
        if peek() == "WITH":
            take()
            exception = take()
            if exception is None or exception in OPERATORS or exception == ")":
                raise ValueError("WITH without exception")
            if exception not in allow:
                problems.append(("LICENCE_NOT_ALLOWED", exception))
        return not problems, problems

    def term():
        ok, problems = factor()
        while peek() == "AND":
            take()
            more_ok, more = factor()
            ok, problems = ok and more_ok, problems + more
        return ok, problems

    def expr():
        ok, problems = term()
        alternatives = [(ok, problems)]
        while peek() == "OR":
            take()
            alternatives.append(term())
        if any(a for a, _ in alternatives):
            return True, []
        return False, [p for _, ps in alternatives for p in ps]

    try:
        ok, problems = expr()
        if position[0] != len(tokens):
            raise ValueError("trailing tokens")
        return ok, sorted(set(problems))
    except ValueError:
        return False, [("LICENCE_UNRECOGNISED", expression)]


def licence_of(package):
    for field in ("licenseConcluded", "licenseDeclared"):
        value = (package.get(field) or "").strip()
        if value not in NOT_ASSERTED:
            return value
    return None


def check_package(package, ref, allow, notices, sources):
    name, version = package.get("name", "?"), package.get("versionInfo", "?")
    where = f"{name}@{version}"
    expression = licence_of(package)
    if expression is None:
        return [f"LICENCE_MISSING:{where}:{ref}"]
    reasons = []
    ok, problems = acceptable(expression, allow)
    for kind, licence in problems:
        reasons.append(f"{kind}:{licence}:{where}:{ref}")
    for licence in identifiers(expression):
        if licence.startswith("AGPL") and not (sources.get(where, {}).get("sourceRef")):
            reasons.append(f"AGPL_SOURCE_MISSING:{where}:{ref}")
            break
    if not re.search(rf"(?<![\w.+-]){re.escape(name)}(?![\w.+-])", notices, re.IGNORECASE):
        reasons.append(f"NOTICE_MISSING:{where}:{ref}")
    return reasons


def evaluate(doc):
    allow = set(doc["allow"])
    notices, sources = doc["notices"], doc.get("sources") or {}
    reasons = []
    if not doc["sboms"]:
        reasons.append("NO_SBOM")
    for entry in doc["sboms"]:
        ref = entry["ref"]
        if not entry.get("spdx"):
            reasons.append(f"SBOM_MISSING:{ref}")
            continue
        for package in entry["spdx"].get("packages") or []:
            reasons.extend(check_package(package, ref, allow, notices, sources))
    reasons = sorted(set(reasons))
    return {"promote": not reasons, "reasons": reasons, "components": sum(
        len(e["spdx"].get("packages") or []) for e in doc["sboms"] if e.get("spdx"))}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input")
    args = parser.parse_args(argv)
    try:
        doc = json.loads(Path(args.input).read_text(encoding="utf-8"))
        result = evaluate(doc)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result["promote"] else 1


if __name__ == "__main__":
    sys.exit(main())
