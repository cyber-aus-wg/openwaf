# Appliance tests (001)

```bash
tools/test.sh appliance
```

Python and `jsonschema` only. `us1/` covers inventory reconciliation, customer
host evidence and the rendered-composition policy, using `fixtures/`. These are
logic tests. They do not install an appliance or observe any network path.

To check a real host (read-only, run from a checkout; nothing is written to it):

```bash
tools/replica.sh ssh python3 -I - --site site-a --asset replica-a < tools/inventory/collect.py > observation.json
tools/inventory/inventory.py register.json observation.json
```

The collector exits 1 when any source could not be read.

## Host tests

`host/` runs on a dedicated test VM with a snapshot named `base` (Debian 13 with
`docker.io`, `docker-cli`, `docker-compose`, `iptables`, `curl` and the pinned
Python image). `run.sh` checks paths and restart, `run-execution.sh` the
execution policy, `run-first-proof.sh` the first end-to-end proof,
`run-activation.sh` the activation request service (`HOST-04`), and
`run-maintenance.sh` the 005 host jobs (needs the pinned Trivy archive and a
cached database). They reset
the VM, so never point them at one in use. Set `REPLICA_NAME` (default `a001`).
