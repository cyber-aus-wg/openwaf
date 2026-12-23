---
title: Operating the identity service
---
Sessions are held in memory, so a restart signs everyone out. Removing a person
from the `openwaf-admins` group in `users.yml` ends their access at their next
request. Back up `users.yml`, the database and the storage key together, with
the key held separately.
