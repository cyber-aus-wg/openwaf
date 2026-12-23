---
title: Getting started
weight: 1
---
## Before you begin

You need the management host name, the private address or approved loopback
tunnel, a trusted certificate authority, an accurate time source and an SMTP
relay with TLS for enrolment. The site network and identity owners supply them.

## Locate the private service

The portal answers only on the management name and private address. It is never
published on the public listener.

## Establish certificate trust

Install the site's certificate authority on the administration workstation and
check the certificate name before signing in. Do not click through a warning.

## Enrol

1. Sign in with your administrator account and password.
2. Register a WebAuthn security key or platform authenticator. A one-time code
   is sent through the site's mail relay to confirm it is you.
3. Set up user verification (PIN or biometric). Sign-in needs both factors.

There is no password reset page and no weaker second factor.

## Publish the first site and verify it

The site renderer is not built yet, so this step cannot be performed. When it
exists, check one permitted request and one denial at the origin, not only at
the gateway.
