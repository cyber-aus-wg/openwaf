# Monitoring development

```sh
python3 -m unittest discover -s tests/monitoring/us1 -p 'test_*.py'
python3 -m unittest discover -s tests/monitoring/us2 -p 'test_*.py'
python3 -m unittest discover -s tests/monitoring/us3 -p 'test_*.py'
python3 -m unittest discover -s tests/monitoring/delivery -p 'test_*.py'
```

Needs Docker with Compose and OpenSSL. Each case starts a disposable
`openwaf-004-*` project with a synthetic collector and notification sink on
internal networks, and removes it. The `delivery` suite also needs `NET_RAW` and
`NET_ADMIN` inside its own containers to see where each service sends; it writes
its record to `evidence/monitoring/delivery/`.

A service that shares another container's network namespace also takes its DNS
settings, so the capture holders copy `dns_search` from the fragment. A volume
that is still empty takes the ownership of the last container to mount it: mount
shared event volumes `nocopy` on the reading side.

Adding an exported field means changing the event schema, the allow list in
`rsyslog.conf` and a canary fixture together. rsyslog quirks that cost time:
regular expressions must be single-quoted constants, and the disk-assisted queue
keeps its own size and discard counters. Grafana does not expand environment
variables inside rule queries, so thresholds are exported as metrics.
