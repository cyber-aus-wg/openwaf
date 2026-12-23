# 007 · Docker distribution tests

Independent fixtures and checks for [feature 007](../../specs/007-docker/spec.md).
Every value here is synthetic: documentation addresses, `.example` names and
secret references only. Nothing here is a deployment value or a key.

## Layout

| Path | Purpose |
| --- | --- |
| `examples/` | Positive site declarations (environment and YAML) and refused inputs under `invalid/` |
| `expected/site-valid.json` | Canonical `site` 1.0.0 document both positive inputs must produce |
| `expected/cases.json` | Expected result, refusal code, field and mutation for each DCK-02 case |
| `test_site_declarations.py` | DCK-02 (T005, T006): declarations from each source, no Docker |
| `test_core_gateway.py` | DCK-01 (T003, T004): Core starts only the gateway; missing trust, policy or hostname prevents exposure |
| `test_core_traffic.py` | DCK-03 (T007, T008) and the first proof (T009): ordinary write once, denied write never, peer isolation, restart |
| `origin/origin.py`, `compose.origin.yaml` | Synthetic origin with per-request receipts, on the gateway's network only |

The tool under test is `deploy/docker/openwaf_docker.py`. Core is rendered from the
root `compose.yaml` (001) and the fragments it includes; nothing is copied.

Expectations were written before the code. A case passes only when the recorded
result is observed on the running code.

## Running

Needs Docker with Compose, OpenSSL and Python 3 with PyYAML. Docker tests use the
project `openwaf-007-test` and loopback port 443 only. A missing tool is an error,
not a skip.

```
python3 -m unittest -v tests/007-docker/test_site_declarations.py
python3 -m unittest -v tests/007-docker/test_core_gateway.py tests/007-docker/test_core_traffic.py
```

## Evidence

Run logs go to the top-level `evidence/007-docker/` folder, which Git ignores.
Nothing under `specs/` or `tests/` holds run output.

## Not yet covered

- IPv6 (DCK-03): the Docker daemon has IPv6 disabled; enabling it is a host change.
- The origin-identity negative (a wrong origin certificate must be refused).
- Variants Standard, Monitored and Full, and the restore and migration cases.

## Scope

These fixtures and checks are test-only. They are not packaged in any bundle,
image or published guide.
