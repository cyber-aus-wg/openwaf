# Retirement of end-of-support software (INV-11, FR-001-01)

Owner: release engineer (001). Dates: [support.json](support.json). Tests: `tests/appliance/support/`.

The task text names `ops/retire.md`. This procedure sits here because `ops/` is outside
feature 001's owned paths; the integration owner may move it.

## Rules

1. Every base OS, image, recovery medium and priority product has a recorded vendor
   end-of-support date with its source and the date it was checked.
2. A component without a recorded date is `review`: it is blocked from promotion and
   from rollback until a date is recorded.
3. Warnings open tickets 90 and 30 days before the end date. A ticket names the
   component, its version, the due date and the action.
4. A component past its end date is `unsupported`. It is blocked from promotion and
   rollback, and it is removed from the live and recovery inventories.
5. Rollback restores only a release whose components all pass the check.

## Procedure

1. Run the status check on the live and recovery inventories:
   `python3 tools/inventory/support.py status policies/support.json live.json recovery.json YYYY-MM-DD > support-status.json`.
   Exit status 1 means at least one component is blocked.
2. Open each ticket in `tickets`:
   - `replace` (warn-90, warn-30): build a replacement release on a supported base, test it, and
     promote it before the due date. Record the ticket ID with the release.
   - `review`: find the vendor date, record it in `support.json` with source and check date, and rerun.
   - `retire` (unsupported): the component is already removed from `live` and `recovery`.
     Remove its routes, package sources and startup entries on the host, and rebuild the
     affected image on a supported base.
3. Do not promote or restore a release while `blocked` is non-empty. Keep the last verified
   release and its original due time; escalate the ticket.
4. Replacement is tested when a rebuilt release passes the status check with an empty
   `blocked` list and the rebuilt image starts on the test VM.

## Decommissioning (no replacement)

Remove the component from the release inputs, the compose fragments and the inventories,
then run the status check again. Record the removal date and the ticket ID in the handoff.

## Known gaps (2026-12-23)

- Recorded: Debian 13 (host and recovery media), Alpine 3.24 (gateway base) and Alpine 3.25
  (identity base).
- Not yet recorded: the other base images and priority products (Grafana, Prometheus,
  rsyslog base, Python, Go, Node, NGINX unprivileged). Each is `review` until dated.
- The daily status run is not yet scheduled on an installed host.
