---
title: Operating the portal
---
Publication is staged and switched in one step. A rejected candidate keeps the
previous content and marks it stale. Removing a component needs no rebuild:
`portal/build.py revoke <component> --out <directory>`.

Health: the home page loads after sign-in. Permissions: read only; the portal
cannot grant access. Updates and recovery: republish from the approved release.
