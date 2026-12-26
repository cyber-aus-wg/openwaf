#!/usr/bin/env python3
"""Execution observations for manifest.review(), from 004 collector events.

The host stamps its location on each event (the converter emits no
location). An execution event counts as an allowed run when its result is
"allowed" and as a denied run when its result is "denied" with the
execution-policy reason; every event seen here was received by the
collector, so collectorReceived is true. Locations with no audit channel
are returned as unsupported coverage, separately from unverified ones.
"""
from datetime import datetime, timezone


def from_events(stamped, unsupported, now):
    """stamped: (event, location) pairs. Returns (observations, unsupported)."""
    latest = {}
    for event, location in stamped:
        if event.get("kind") != "execution":
            continue
        entry = latest.setdefault(location, {"location": location, "observedAt": event["time"],
                                             "allowedRan": False, "deniedRefused": False,
                                             "collectorReceived": True})
        entry["observedAt"] = max(entry["observedAt"], event["time"])
        if event.get("result") == "allowed":
            entry["allowedRan"] = True
        elif event.get("result") == "denied" and event.get("reason") == "execution-policy":
            entry["deniedRefused"] = True
    return sorted(latest.values(), key=lambda entry: entry["location"]), list(unsupported)


def stamp(location, events, now=None):
    """Attach a location to converter events (the host knows its own)."""
    return [(event, location) for event in events]
