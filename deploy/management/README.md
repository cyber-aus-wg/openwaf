# Private management service

An unprivileged NGINX that serves the portal and guides and asks Authelia about
every protected request, plus the Authelia service itself. Owned by
[003](../../specs/003-administration/plan.md); 001 integrates `compose.yaml`.

## Values to state

`OPENWAF_MANAGEMENT_ADDRESS` (a private address or `127.0.0.1`; no default),
`OPENWAF_PORTAL_HOST`, `OPENWAF_PORTAL_URL` (`https://host:port`),
`OPENWAF_NTP_ADDRESS`, `OPENWAF_SMTP_ADDRESS`, `OPENWAF_SMTP_SENDER`,
`OPENWAF_SMTP_USERNAME`. Optional: `OPENWAF_MANAGEMENT_PORT` (8443),
`OPENWAF_ROOT` (`/srv/openwaf`).

## Files the installer places under `OPENWAF_ROOT`

| Path | Content |
| --- | --- |
| `management/nginx.conf.template` | This folder's template |
| `management/tls/portal.crt`, `portal.key` | Site certificate, readable by uid 101 |
| `identity/…` | See [identity](../identity/README.md) |
| `portal/` | Publication directory of `portal/build.py`, readable by uid 101 |

The `identity-state` volume must be created owned by `8000:8000`; an empty
volume is otherwise root-owned and the identity service cannot start.

## Tests

`python3 -m unittest discover -s tests/administration/access` renders the
fragment through the appliance policy and runs the routes on loopback.
