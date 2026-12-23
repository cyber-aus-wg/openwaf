# 007 · Distribution and installation contract

[Plan](plan.md) · [Shared settings](../006-wizard/contract.md) · [Acceptance cases](spec.md)

## Choose one stack

Use **Standard** for a first installation with a browser. Core suits operators who already manage certificates and policies. Monitored adds observability to Core. Full includes the GUI and monitoring. Treat “Managed” as an earlier name for Standard. Host responsibility is a separate choice.

| Capability | Core | Standard | Monitored | Full |
|---|---|---|---|---|
| 001 gateway and 002 rules | Yes | Yes | Yes | Yes |
| Configuration | File or environment | 006 wizard or import | File or environment | 006 wizard or import |
| Private 003 NGINX, Authelia, catalogue, Blazor, Hugo and setup API | External administration | Included | External administration | Included |
| Bounded local security logs and protected delivery | Required | Required | Required | Required |
| 004 rsyslog delivery, adapter, exporter, Prometheus and Grafana OSS | External equivalent | External equivalent | Included | Included |
| 005 update and recovery responsibilities | External | External | External | Integrated coordination |
| Independent backup custody, key custody and site evidence | Required | Required | Required | Required |

These are capabilities. Generate and version the exact service, process, network, health and volume inventory per platform. Use the same pinned gateway digest per platform across all four. One steady-state gateway container for Core. Static resources share the approved private server. Monitoring without bundled management requires an approved private MFA destination. Otherwise keep dashboards unreachable. No anonymous or default credentials. No new public administration, metrics or log ports.

## Operator journey

1. Select variant and either `customer-host` or `managed-debian`. Download a signed bundle for the supported architecture. Verify signatures against independently provisioned trust and import pinned images offline if required. Provide a short local operator guide before first start.
2. Choose explicit public IP and, where applicable, a distinct private management IP and stable DNS name. Preflight Docker Engine, Compose, storage, clock, ports, network segregation, upstream access, recovery and policy signatures before mutation. A transient unprivileged helper or trusted release tool prepares files. Never grant Docker access to the containers.
3. Render one complete `compose.<variant>.yaml`. Validate the resolved Compose model against a separately maintained allow-list. Do not combine overlapping profiles. For Standard the resulting operator commands after verified preparation are

   `docker compose -p openwaf -f compose.standard.yaml config --quiet`

   `docker compose -p openwaf -f compose.standard.yaml up -d`

   `docker compose -p openwaf -f compose.standard.yaml ps`

   These are target commands for the future bundle. The gateway must independently refuse unapproved state even if someone skips preflight.
4. For Standard or Full generate a unique, persistent management key and self-signed certificate on first run when none was supplied. Show the fingerprint through a trusted local channel. Verify trust before enrolment. Open `https://<private-name>/setup` and follow 006. Keep public publishing disabled until approved. For Core or Monitored validate the externally signed settings before starting the gateway.
5. Show readiness separately for management, enforcement, delivery and external evidence. Verify the intended site through the gateway and prove direct origin access is restricted from an independent client. Provide a documented stop and recovery flow preserving volumes.

## Proposed input mapping

| Input | Rule |
|---|---|
| OPENWAF_PUBLIC_IP | Explicit approved public-side bind IP. TCP 443 to gateway 8443. Reject wildcard and unintended IPv6 exposure. |
| OPENWAF_MANAGEMENT_ADDRESS, OPENWAF_PORTAL_HOST | Private address and certificate hostname for Standard and Full. Bind private HTTPS 443 only on the separate address. Reject missing or overlapping binding. |
| OPENWAF_HOSTNAME | Public site DNS name. No protocol or path. |
| OPENWAF_ORIGIN, OPENWAF_ORIGIN_NAME | Example `https://192.0.2.20:443` and `app.internal.example`. Require verified identity and approved trust reference. |
| OPENWAF_TLS | Explicit provisioned certificate reference or approved issuance mode. Public trust must never downgrade automatically. |
| OPENWAF_PROFILE | Approved signed profile. Default to Standard blocking when supported. Reject unknown options. |

Use one site via environment or multiple via YAML. Both use the same 006 validation. The proposed YAML shape below is an import fixture, not a signed policy. Resolve references separately using the approved secret store.

```yaml
sites:
  - hostname: www.example.org
    origin: https://192.0.2.20:443
    originName: app.internal.example
    trustRef: origin-ca
    certificateRef: site-cert
    profile: standard
```

Keep keys, passwords and tokens out of environment variables, command arguments, labels, examples and image layers. Reject duplicate site declarations or simultaneous writers. Wizard import creates a draft. Require an explicit ownership transfer and revision comparison before switching to file management. No silent precedence on restart.

## Installation invariants and tests

- Keep the approved unprivileged gateway process, read-only root, bounded temporary storage, explicit read-only policy mounts, dropped capabilities, no new privileges and no host networking. Test effective settings and restart behaviour. Never replace the verified start path with an image's unrestricted default.
- Only enable approved HTTPS upstream behaviour. Reject unsupported plaintext forwarding, WebSockets and HTTP/2 or HTTP/3 until separately supported. Only allow TCP 80 for a separately approved HTTP-01 challenge path. DNS-01 runs via scoped external provisioning or guided record updates. Keep DNS credentials off the gateway.
- Assert the rendered model and actual containers using Compose, Docker inspect, host listener inspection and isolated HTTP/TLS client checks. Include separate public, management and origin peers. Test IPv4 and IPv6. Verify certificate identity with trusted test roots. Compare receipt IDs with independent origin logs. Never disable verification to make tests pass.
- Customer hosts supply signed or otherwise approved external evidence for patching, logging, access and recovery. Managed Debian uses 005 host-side automation. Refresh apt metadata, evaluate and install approved updates, verify restart requirements and retest. Never modify running image packages. Rebuild and replace images by approved digest. No container receives host maintenance rights.
- Before changing variants freeze writers, inventory active revisions, snapshot protected state to independent restic custody and prove restoration. Verify replacement controls before retiring services. Remove orphan routes, listeners and grants. Retain volumes. On interruption reconcile before retry. Never roll back revocations or install expired policy.
- Execute 4 × 2 clean installs and restores plus 4 × 3 directed changes on each host profile. Include Core → Full, Full → Core and Monitored → Standard. Compare against independent service manifests. Repeat after a bad upgrade and after reboot. A missing equivalent control blocks the operation. Each advertised path must have a proven successful procedure.

## Accepted decisions, 2026-12-23 (review.md H-15)

- **Monitored set:** gateway, logging, adapter, exporter, Prometheus and Grafana. The identity adapter is excluded, because Monitored has no identity database.
- **Input names:** `OPENWAF_TRUST_REF` (trust reference name, resolved through the approved secret store; no key material), `OPENWAF_BODY_BYTES`, `OPENWAF_CONNECT_SECONDS` and `OPENWAF_READ_SECONDS` (site limits, required and never defaulted). Monitored operator values come from one `--values FILE` in KEY=VALUE form, using only names from the 001 definition. A missing value that a selected service uses refuses with `MISSING_VALUE` before activation.
- **Profile mapping:** `OPENWAF_PROFILE=standard` maps to policy `baseline`; other profiles are refused as unsupported. Site id `site-1`, revision `first-run`, expected active revision `none`.
- **Standard and Full:** rendered only when the 006 setup API, the static portal and, for Full, the 005 coordination service exist in the 001 definition. Until then the renderer refuses those variants by name.
- **Exit codes:** handled refusals exit 2; an uncaught exception also exits 2, with a test that a crash is never reported as a refusal.
- **IPv6:** the IPv6 cases of DCK-03, T007 and T008 run inside the disposable test VM, which may enable IPv6 in its daemon. The development host is not changed. IPv4-only evidence is not accepted.
