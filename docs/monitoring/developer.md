# Monitoring development

```sh
python3 -m unittest discover -s tests/monitoring/us1 -p 'test_*.py'
python3 -m unittest discover -s tests/monitoring/us2 -p 'test_*.py'
python3 -m unittest discover -s tests/monitoring/us3 -p 'test_*.py'
python3 -m unittest discover -s tests/monitoring/delivery -p 'test_*.py'
python3 -m unittest discover -s tests/monitoring/us1 -p 'test_identity_guards.py'   # R5 guards alone
```

Every rig names its own project `openwaf-004-NAME-xxxxxx`, with a random suffix,
so volumes left by an interrupted run are never read as this run's records. The
rig uses existing `openwaf/NAME:local` images by tag and builds only a missing one.

Needs Docker with Compose and OpenSSL. Each case starts a disposable
`openwaf-004-*` project with a synthetic collector and notification sink on
internal networks, and removes it. The `delivery` suite also needs `NET_RAW` and
`NET_ADMIN` inside its own containers to see where each service sends; it writes
its record to `evidence/monitoring/delivery/`.

A service that shares another container's network namespace also takes its DNS
settings, so the capture holders copy `dns_search` from the fragment. A volume
that is still empty takes the ownership of the last container to mount it: mount
shared event volumes `nocopy` on the reading side.

The identity reader is read-only, offline and allow-listed (review H-18, owner
decision Q12). `test_identity_guards.py` fails if it could write the sign-in
database, select a column it does not name, emit a field outside the event
contract, or run with a network or a writable mount.

The process converter (`adapter/process_events.py`) reads auditd's raw records and
never writes argument values. Its events carry no command line, because the event
schema has no field for one; matching a command to a case needs a schema change
from the owner of `schemas/`. Its `activeRevision` is a digest of the audit rules
file, not proof that the daemon loaded them. Shared-schema limit: the schema allows
`unrecorded` only for maintenance and identity privilege records.

Adding an exported field means changing the event schema, the allow list in
`rsyslog.conf` and a canary fixture together. rsyslog quirks that cost time:
regular expressions must be single-quoted constants, and the disk-assisted queue
keeps its own size and discard counters. Grafana does not expand environment
variables inside rule queries, so thresholds are exported as metrics.
