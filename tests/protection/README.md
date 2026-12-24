# Gateway protection tests

| Folder | Covers | Needs |
| --- | --- | --- |
| `us1/` | Two sites: identity, unknown hosts, forwarding headers, sessions, uploads, replay, outage, certificate replacement | Docker, OpenSSL |
| `us2/` | Candidate refusals, eight-step marker case, shipped-rule denials, stale edits, exceptions, limits, rate, restart, composition policy; `test_upstream.py` (staged Core Rule Set, read-only mount, gateway cannot write it), `test_limits_template.py` (limits template refused until filled) | Docker, OpenSSL |
| `boundary/` | Origin disclosure, redirects and cookie domains, permitted listeners, plain HTTP, IPv4 and IPv6 (listener and origin). Synthetic; no host network controls | Docker with IPv6 on user networks, OpenSSL |
| `contracts/` | Versions and assumptions agreed with supplying features, checked against the schemas and pins; not independently reviewed | |
| `application/` | API and browser parity, direct origin against gateway; loaded by `us1/test_application.py` | Docker, OpenSSL |
| `fixtures/` | Positive and negative static fixtures; `expected.json` states each outcome, checked by `us2/test_fixtures.py` | |
| `regression/` | Legitimate corpus, go-ftw and k6 baseline (`run.py`, run by hand) | Docker, OpenSSL, go-ftw, k6, PyYAML |
| `rig/` | Shared harness: two synthetic origins added to the real gateway fragment | |
| `packaged/` | The pinned image on its own | Docker, OpenSSL |
| `windows/` | Synthetic IIS origin on the Windows test host, scheduled isolated session, sanitised export; `run.py` and host-free guard tests. Not Goat, not Trex | SSH to the Windows test host (`OWF_WIN_TARGET`) |

```sh
python3 -m unittest discover -s tests/protection/us1
python3 -m unittest discover -s tests/protection/us2   # includes a wait of about 75 s for expiry
python3 -m unittest discover -s tests/protection/packaged
python3 -m unittest discover -s tests/protection/boundary
python3 -m unittest discover -s tests/protection/contracts
```

```sh
# SC-002-02 with its redacted record; evidence/ is git-ignored.
mkdir -p evidence/002-protection
OPENWAF_EVIDENCE=$PWD/evidence/002-protection/sc-002-02.json \
    python3 -m unittest discover -s tests/protection/us2 -p test_sc_002_02.py

# Shipped-policy regression and baseline workload. The archive is the CRS v4.25.3
# tag from GitHub; run.py refuses any other digest.
python3 tests/protection/regression/run.py --crs coreruleset-4.25.3.tar.gz \
    --out evidence/002-protection/regression.json
```

The browser journey runs Chromium in the image built from
`application/Dockerfile` (pinned by digest and wheel hashes), so no browser is
installed on the host. It is a test-only build input of about 3.6 GB and needs
scanning with the others.

Projects are named `openwaf-002-*`, ports are on loopback and containers are
removed afterwards. A missing tool is an error, not a skip.

The Windows track (`windows/`, see `docs/protection/windows-reference.md`) runs a synthetic origin under IIS on the test host. Its unit tests run with `python3 -I -m unittest discover -s tests/protection/windows -p 'test_*.py'`; the host session needs `OWF_WIN_TARGET` and `OWF_WIN_SANITISE`.

These results are against a synthetic origin, written and run by the
implementer. They are not results for Goat or IIS, not an independent verdict
and say nothing about the effectiveness of the rule set. The browser suite
(WEB-01) runs against the synthetic application only. go-ftw and k6 results are a
baseline: no load, resource or false-positive budget is agreed, so they give no
PERF, API-04 or WAF-05 verdict. The Windows comparison has not been run.
