---
title: Remove an administrator
---
1. Remove `openwaf-admins` from the person's groups in `users.yml`.
2. From their old session, open the portal: it must be refused.
3. Delete their authenticators with `authelia storage user webauthn delete`.
4. To undo, restore the group after a fresh approval.
