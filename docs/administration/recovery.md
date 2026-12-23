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

## Emergency access

Use the site's independent console. There is no hidden account and no switch
that disables authentication.

## After restoring

Sign in afresh, check revoked people are still refused, and confirm the guides
show the running version. Check protection separately from the portal.
