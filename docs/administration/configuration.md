---
title: Configuration
weight: 2
---
| Setting | Owner | Default | Constraint | Secret | Takes effect |
| --- | --- | --- | --- | --- | --- |
| `OPENWAF_PORTAL_HOST` | Identity owner | none | Private DNS name | no | Recreate management services |
| `OPENWAF_MANAGEMENT_ADDRESS` | Network owner | none | Private address or `127.0.0.1` | no | Recreate management services |
| `OPENWAF_ROOT` | Installer | `/srv/openwaf` | Site files, read-only | no | Recreate management services |
| `session_secret`, `storage_key`, `reset_secret` files | Identity owner | none | At least 64 random characters | yes, files | Restart identity |
| `smtp_password` file | Identity owner | none | TLS relay | yes, file | Restart identity |
| `users.yml` | Identity owner | empty | Argon2id hashes only | yes | Reloaded on change |

## Administrator access

The site access owner keeps the grant records (actor, a different approver,
expiry, last use, revalidation) and a separate revocation list on the host.
`deploy/identity/grants.py` gives or withdraws administrator access from them;
run `grants.py revoke` to end access at once, including a running session. To
undo a revocation, approve a new grant with a new identifier.

## Change a certificate

Replace `tls/portal.crt` and `tls/portal.key` under the site root, then reload
the management proxy. To undo, restore the previous pair and reload again.

## Exceptions, logging, networking, backup and updates

Scoped policy exceptions, log delivery, host networking, backup and updates
belong to features that are not built yet. Their settings will be listed here.
