# Backup and recovery

Under development. The restore has been exercised only into a temporary folder with a
local restic repository. No clean host has been restored and no recovery target is approved.

## Custody

Run restic from a backup worker administered separately from the gateway. It pulls a
restricted export from the host. Keep the repository password, delete and prune rights
and the recovery copy off the gateway, and hold them in different roles from application
administration. Append-only storage alone does not stop one user reading another's backup.

## A recovery set

One set holds configuration, policy, identity users, identity database (including TOTP
enrolment and sessions), application state, permissions, release reference and documents,
with a digest for each and the time of the newest revocation it contains. Keys are held
separately and named by reference. A set missing any member is not uploaded and does not
replace the last complete one. Back up on the approved schedule and before a migration or
major upgrade.

## Restore order

1. Declare the incident and note the time. Keep the replacement host isolated.
2. Get the current revocation list from its authority, not from the backup.
3. Check the repository, restore into an empty folder and check every member digest.
4. Confirm the set's release is still eligible.
5. Apply current revocations. Older or missing revocations keep the host isolated.
6. Verify sign-in, isolation, versions, portal, logs, a permitted write and a denied write.
7. Admit traffic only when every check passes and the targets below are met.

After a restore, require fresh sign-in.

## Measurements

Recovery time runs from the declared incident to verified service. Data age is the time
from the set's creation to the incident. The site approves both targets and the retention
period before any unattended change. There are no defaults: without targets the restore
is not admitted.
