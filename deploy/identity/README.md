# Identity service

Authelia 4.39 with a local user file and SQLite. Password plus WebAuthn with
user verification; no TOTP, passkey-only, remembered or self-reset sign-in.

## Files under `OPENWAF_ROOT/identity`

| Path | Content |
| --- | --- |
| `configuration.yml`, `notifier.yml` | This folder's files |
| `users/users.yml` | Argon2id hashes; administrators are in `openwaf-admins` |
| `secrets/session_secret`, `storage_key`, `reset_secret` | At least 64 random characters each |
| `secrets/smtp_password` | Mail relay password |

All must be readable by uid 8000 and by nobody unrelated. Keep a copy of
`storage_key` apart from the database backup. Never commit any of them.

Sessions are in memory: restarting the service signs everyone out.
