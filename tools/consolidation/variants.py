#!/usr/bin/env python3
"""Consolidated variant inventory checks (FR-009-15, CON-15; T045 GREEN).

Compare the exact runtime inventory of an installation with the independent
manifest for its variant. Reject extra authority: unlisted containers, stale or
unapproved routes, unexpected published ports and transient jobs that still run.

T044 RED recorded against the stub. T045 GREEN implements the comparison only;
the 007 renderer and 001 service fragments still need their own change (outside 009 paths).
"""


class VariantError(Exception):
    """Raised when a runtime inventory does not match its independent manifest."""


def expected_service_set(expected, variant, include_optional=False):
    """Return the approved service names for a variant, optionally with Grafana."""
    entry = expected["variants"][variant]
    names = list(entry["services"])
    if include_optional:
        names += list(entry.get("optional", []))
    return names


def _extra_authority(runtime, expected):
    allowed = set(expected_service_set(expected, runtime["variant"], include_optional=True))
    approved_ports = runtime.get("approvedPublishedPorts", {})
    approved_routes = {r["path"] for r in runtime.get("approvedRoutes", [])}
    findings = []
    for service in runtime["services"]:
        if service["name"] not in allowed or service.get("kind") == "unlisted":
            findings.append(f"unlisted service {service['name']}")
        for port in service.get("publishedPorts", []):
            if port not in approved_ports.get(service["name"], []):
                findings.append(f"unexpected published port {port} on {service['name']}")
    for route in runtime.get("routes", []):
        if route.get("present") and route["path"] not in approved_routes:
            findings.append(f"stale route {route['path']} to {route['target']}")
    for job in runtime.get("transientJobs", []):
        if job.get("state") == "running":
            findings.append(f"transient job {job['name']} still running")
    return findings


def _missing_services(runtime, expected):
    present = {s["name"] for s in runtime["services"]}
    return [f"missing service {name}"
            for name in expected_service_set(expected, runtime["variant"]) if name not in present]


def compare_variant_inventory(runtime, expected):
    """Return a list of findings. An empty list means the inventory matches exactly.

    Each finding names the inventory entry that differs.
    """
    return _missing_services(runtime, expected) + _extra_authority(runtime, expected)


def reject_extra_authority(runtime, expected):
    """Return findings for orphan containers, stale routes, unexpected published
    ports and transient jobs that are still running."""
    return _extra_authority(runtime, expected)
