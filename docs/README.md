# Guides

These pages are for OpenWAF **developers**: [setting up your tools](getting-started.md)
and [the test VM](test-vm.md). Guides for people installing and running OpenWAF
are listed below.

No operator guides are written yet. Feature 003 owns assembly and the portal. Each
feature writes its own guides under a subfolder named after it, such as
`docs/protection/`, when it has content.

| Guide | Minimum operator result |
| --- | --- |
| Getting started | Locate the private service, establish certificate trust, enrol, publish a first site, verify a permitted request and a denial. |
| Configuration | For each setting: source, owner, default, constraint, precedence, secret reference, reload and persistence, with undo. |
| Implementation | Topology, dependencies, trust, request and administration paths, updates and logs. |
| Recovery | Symptoms, logs, contacts, identity and certificate failures, emergency access, restore and post-recovery tests. Ship an independent copy. |

Details: [003 plan](../specs/003-administration/plan.md).
