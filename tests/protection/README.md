# Gateway protection tests

| Folder | Covers | Needs |
| --- | --- | --- |
| `us1/` | Two sites: identity, unknown hosts, forwarding headers, sessions, uploads, replay, outage, certificate replacement | Docker, OpenSSL |
| `us2/` | Candidate refusals, eight-step marker case, shipped-rule denials, stale edits, exceptions, limits, rate, restart, composition policy | Docker, OpenSSL |
| `rig/` | Shared harness: two synthetic origins added to the real gateway fragment | |
| `packaged/` | The pinned image on its own | Docker, OpenSSL |

```sh
python3 -m unittest discover -s tests/protection/us1
python3 -m unittest discover -s tests/protection/us2   # includes a wait of about 75 s for expiry
python3 -m unittest discover -s tests/protection/packaged
```

Projects are named `openwaf-002-*`, ports are on loopback and containers are
removed afterwards. A missing tool is an error, not a skip.

These results are against a synthetic origin, written and run by the
implementer. They are not results for Goat or IIS, not an independent verdict
and say nothing about the effectiveness of the rule set. The browser suite
(WEB-01), go-ftw, k6 and the Windows comparison have not been run.
