---
title: Replace the management certificate
---
1. Keep a copy of the current certificate and key.
2. Put the new pair in `tls/` under the site root.
3. `docker compose exec management nginx -t`, then reload.
4. Check the certificate name and dates from the workstation.
5. To undo, restore the old pair and reload.
