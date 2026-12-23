# Monitoring tasks

## Reconcile after an outage

1. Copy the local ledger: `accepted.jsonl` from the `logging-records` volume.
2. Obtain the collector's receipts for the same period, one JSON record per line.
3. Run:

   ```sh
   deploy/monitoring/reconcile.py accepted.jsonl received.jsonl --replay replay.log
   ```

   Exit 0 means every record was received and nothing is unexplained. Duplicates
   are listed separately and counted once.
4. To resend the gap, place `replay.log` in the `producer-logs` volume, then
   reconcile again.

## Change the collector certificate

1. Confirm the new chain and name with the collector custodian.
2. Replace the files under `monitoring/tls/` and restart `logging`.
3. Send a labelled synthetic event and confirm receipt at the collector.
4. To undo, restore the previous files and restart. Queued records are kept.

## Change alert rules

Edit `deploy/monitoring/grafana/provisioning/`, run the monitoring tests, copy to
the site folder and restart `grafana`. Restore the previous copy to roll back.
