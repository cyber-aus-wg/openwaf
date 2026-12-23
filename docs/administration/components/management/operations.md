---
title: Operating the management proxy
---
Health: `docker compose ps management`. It listens on one private address.
Every request except sign-in is checked with the identity service. Reload after
a certificate change with `docker compose exec management nginx -s reload`.
