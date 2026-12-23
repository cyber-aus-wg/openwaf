# Docker distribution (feature 007)

> Status: partial. The Core and Monitored variants render and the Core proof runs. Standard
> and Full are refused by name until their services exist in the 001 definition. This page is
> for developers and operators who test or run the Docker tool directly; it is not a substitute
> for the installation guide.

## Commands

`deploy/docker/openwaf_docker.py` is the only entry point. It reuses the 002 activation
unchanged and renders each variant from the 001 root definition (`compose.yaml`); no service
definition is copied.

```sh
# 1. Declare the site (no Docker needed). One input file per installation.
python3 deploy/docker/openwaf_docker.py site --input SITE.env --out site.json

# 2. Activate and render the Core variant (gateway only).
python3 deploy/docker/openwaf_docker.py first-run --variant core --site site.json \
    --bundle BUNDLE_DIR --secrets SECRETS_DIR --public-key sign.pub \
    --state STATE_DIR --out OUT_DIR --public-ip ADDRESS [--gid N]
docker compose -p openwaf -f OUT_DIR/compose.core.yaml up -d

# Monitored needs its operator values, one KEY=VALUE file, names from the 001 definition only.
python3 deploy/docker/openwaf_docker.py first-run --variant monitored --values VALUES.env ...
```

The site declaration takes exactly one input: an environment file (`OPENWAF_HOSTNAME`,
`OPENWAF_ORIGIN`, `OPENWAF_ORIGIN_NAME`, `OPENWAF_TRUST_REF`, `OPENWAF_TLS`, `OPENWAF_PROFILE`,
`OPENWAF_BODY_BYTES`, `OPENWAF_CONNECT_SECONDS`, `OPENWAF_READ_SECONDS`) or a YAML `sites:` list.
Secret values never go into either; they are references (`secret:trust/...`, `secret:tls/...`).

`OPENWAF_PROFILE=standard` maps to the `baseline` policy; other profiles are refused.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Rendered, or declared |
| 1 | Refused with a named code (JSON on stdout), nothing written |
| 2 | Could not run: a missing input or value, an unavailable tool, or any uncaught failure (a crash is never reported as a refusal) |

## Variants

| Variant | Services | Published ports | Status |
| --- | --- | --- | --- |
| Core | gateway | gateway 443 on the stated address | Rendered; first proof passes on the implementer's run |
| Monitored | gateway, logging, adapter, exporter, Prometheus, Grafana | gateway only | Rendered and validated; not started |
| Standard | needs the 006 setup API, static portal | - | Refused by name |
| Full | needs Standard plus the 005 coordination service | - | Refused by name |

The identity adapter is not in Monitored: Monitored has no identity database.

## Testing

Tests live in `tests/007-docker/` (see its README). Host-only checks need Python 3 and, for
the Monitored render and the Docker cases, Docker with Compose and OpenSSL. IPv6 cases run only
inside the disposable replica, never on a development workstation:

```sh
REPLICA_NAME=c007 REPLICA_SSH_PORT=2237 tools/setup-vm.sh
# inside the replica: Docker with IPv6 in its daemon (daemon.json: ipv6, fixed-cidr-v6,
# ip6tables, experimental, userland-proxy), the 002 rule set staged with
# deploy/gateway/upstream/stage.py, then the 007 suites with OPENWAF_UPSTREAM_RULES set.
```

Remove the replica when finished: `REPLICA_NAME=c007 tools/replica.sh destroy`.
