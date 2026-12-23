---
title: Recovery
weight: 4
---
Keep a copy of this recovery guide off the appliance.

| Symptom | Where to look | Action |
| --- | --- | --- |
| Certificate warning | `docker compose logs management` | Check name, chain, expiry and workstation clock |
| Sign-in loops | Identity log | Check the portal host name matches the certificate and cookie domain |
| Every page refused | `docker compose ps` | The identity service is down. Restore it; do not bypass the check |
| Lost authenticator | Identity owner | Delete the lost credential with `authelia storage user webauthn delete` and enrol again |
| Portal marked stale | Publication output | Fix the rejected inventory or guide, then publish again |

## Certificate failure

1. Check the expiry, names and chain of `management/tls/portal.crt` from the
   site console.
2. Obtain a replacement for the same management name from the site authority.
3. Keep the old files, put the new certificate and key in `management/tls`
   (readable by uid 101), and restart the `management` service.
4. Sign in from the administration workstation without any warning. To undo,
   put the old files back and restart.

## Identity outage

Every protected page is refused while the identity service is down. Check its
log, the time source, and that `identity` files and the `identity-state` volume
are readable by uid 8000. Restart the `identity` service. Everyone signs in
again.

## Configuration failure

Run `nginx -t` in the `management` service and read the identity log for the
rejected key. Restore the last known files and restart the service that uses
them.

## Portal failure

Protection does not depend on the portal. Open this copy, and check protection
separately with one permitted request and one denial observed at the origin.

## Emergency access

Use the site's independent console. There is no hidden account and no switch
that disables authentication.

## Roll back

For the portal and guides, publish the earlier inventory again with
`portal/build.py publish`. Components revoked since then stay revoked. Release
rollback of the services themselves follows the maintenance procedure.

## Restore

Restore identity files, the identity database and its separately held storage
key together. Before management is reachable, restore the current access grants
and revocation list and run `deploy/identity/grants.py reconcile`: a restored
user file can otherwise name an administrator whose access has ended.

## After restoring

Sign in afresh, check revoked people are still refused, and confirm the guides
show the running version. Check protection separately from the portal.

## Copy to keep off the appliance

Run `portal/recovery/package.py build PORTAL/current --out DIR`, move `DIR` to
separate media and check it there with `portal/recovery/package.py verify DIR`.
Repeat after each publication.
