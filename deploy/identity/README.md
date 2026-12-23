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

## Access grants

`grants.py` makes membership of `openwaf-admins` follow the site's grant records;
adding a user to that group by hand does not last. It needs `python3-yaml`,
`python3-jsonschema` and `tools/contracts.py` with the shared schema.

| Input | Content |
| --- | --- |
| Grant store | `{"grants": [...]}`, each an [access grant](../../schemas/access-grant.schema.json) |
| Revocation list | A JSON list of grant identifiers. It must exist; `[]` to begin. Keep it apart from the store and never restore an older one |
| User file | `users/users.yml`; rewritten as YAML, comments are not kept |

A grant counts only for target `management` and scope `admin`, approved by
someone else, not revoked, and before the first of: its expiry, 45 days after the
later of approval and last use, and 12 months after revalidation. Unusable
records withdraw every administrator.

`reconcile` applies the records once, `revoke ID --approver NAME` records a
revocation and applies it, and `watch` applies them every 300 seconds and at the
next limit. Run `reconcile` after a restore before management is reachable.

Every change is appended to `grant-changes.jsonl`, beside the revocation list,
and never rewritten: `admin-granted` and `admin-withdrawn` name the user, the
governing grant, that grant's approver and the cause (`GRANTED`, a refusal code
or `REVOKED`); `revoked` names the grant and the approver who named on the command
line. A revocation without an approver is refused. Where no grant governs a
withdrawal the approver is `unrecorded`, and the record says so.

`use ID` records privileged use. Each enforcement point calls it as it
authorises a privileged action, and only then:

| Caller | Owner | Call |
| --- | --- | --- |
| Setup API | 006 | before each privileged change it applies |
| Host tools (activation, maintenance, rule updates) | 001, 005, 008 | before the privileged step runs |

It refuses a grant that is not current (exit 2, nothing written), otherwise sets
`lastUsedAt` to the later of the stored value and now, and reapplies the
records. A caller that is refused must not perform the action. Without these
calls a grant ends 45 days after approval. Ordinary sign-in never records use.
No call site exists in this checkout yet: those callers are owned outside 003,
and installing and supervising `watch` on the host is 001's task.
