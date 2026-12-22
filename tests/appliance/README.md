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
