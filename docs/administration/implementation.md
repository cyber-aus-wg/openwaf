---
title: Implementation
weight: 3
---
## Topology

```text
admin workstation --TLS--> management proxy --auth check--> identity service
                                |
                                +--> portal files and guides (read only)
public client    --TLS--> gateway --> protected application   (separate network)
```

## Dependencies and trust

The management proxy asks the identity service about every protected request. If
the identity service is unavailable the proxy refuses the page. The portal is
static and grants no permission. The gateway does not depend on any of them.

## Tracing a decision

A sign-in or refusal is recorded by the identity service and the proxy. Gateway
allow and deny records belong to the gateway and monitoring features.
