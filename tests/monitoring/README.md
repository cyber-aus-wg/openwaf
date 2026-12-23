# Monitoring tests

See [developer notes](../../docs/monitoring/developer.md). `us1` covers
projection and redaction, the gateway, identity, activation, maintenance and access
adapters, and a run in which the host adapters' records reach the synthetic collector
(`test_host_records_reach_collector.py`). `us2` delivery and reconciliation, `us3` alerts and
access, `delivery` ledgers across saturation and restart and
each service's outbound destinations. All data is synthetic. A missing Docker or OpenSSL is an error.
