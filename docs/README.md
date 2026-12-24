# Guides

These pages are for OpenWAF **developers**: [setting up your tools](getting-started.md)
and [the test VM](test-vm.md). Guides for people installing and running OpenWAF
are listed below.

The published guide index is
<https://cyber-aus-wg.github.io/openwaf/guides/>. The website is built from this
folder and [website/](../website/README.md); everything under `docs/` is public.

Operator guides so far, for review rather than production use:
[protection](protection/README.md), [administration](administration/getting-started.md),
[monitoring](monitoring/README.md) and [maintenance](maintenance/README.md). No
installation guide exists yet; the owner-defined
[MVP scope](../design/mvp-scope.md) targets an installable Core appliance as the
next milestone. Feature 003 owns assembly; each feature writes its
own guides under its subfolder. The minimum each operator guide must reach:

| Guide | Minimum operator result |
| --- | --- |
| Getting started | Locate the private service, establish certificate trust, enrol, publish a first site, verify a permitted request and a denial. |
| Configuration | For each setting: source, owner, default, constraint, precedence, secret reference, reload and persistence, with undo. |
| Implementation | Topology, dependencies, trust, request and administration paths, updates and logs. |
| Recovery | Symptoms, logs, contacts, identity and certificate failures, emergency access, restore and post-recovery tests. Ship an independent copy. |

Details: [003 plan](../specs/003-administration/plan.md).
