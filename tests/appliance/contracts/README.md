# 001 · Wave 0 contract confirmation

Confirmed by the repository owner on 2026-12-24 (task T001). This record states
what was confirmed, the versions in force and the assumptions that remain open.
Under constitution 5.0.0 (amendment `design/constitution-amendment-review-gate.md`,
2026-12-24) no separate independent-review gate blocks a task; the owner's
confirmation completes T001, and the whole product is subject to review after
development.

## What was confirmed

- The Wave 0 shared contracts (sixteen schemas at version 1.0.0, `schemas/`,
  validated by `tools/contracts.py`) are the contract 001 builds against.
- One maintainer is assigned to root composition: feature 001 owns the root
  `compose.yaml` and its bindings (`CONTRIBUTING.md`, file ownership table).
  No other feature changes the root bindings; 005 requests a new revision
  through the host interface only.
- The packaged OWASP NGINX gateway image is pinned by digest in
  `deploy/gateway/compose.yaml` (the digest recorded there is the one the
  deliverable was built from).

## Versions in force

| Component | Version / pin | Where recorded |
| --- | --- | --- |
| Shared schemas | 1.0.0, sixteen contracts, all drafted | `schemas/README.md`, each `$id` |
| Gateway image | `ghcr.io/coreruleset/modsecurity-crs@sha256:a382a123…f1c44` | `deploy/gateway/compose.yaml:5` |
| CRS rules | staged from the pinned upstream manifest, digests recorded per file | `deploy/gateway/upstream/stage.py`, `/srv/openwaf/upstream/MANIFEST.json` at install time |
| Release images (management, identity, exporter, prometheus, grafana, rsyslog) | no defaults; supplied by the installation environment | `deploy/*/compose.yaml` `${…:?}` references |

## Assumptions and open items

- The schemas are **drafted**, not defined: producer and consumer tests arrive
  with each feature (`schemas/README.md`). 001 consumes them through fixtures
  and `tools/contracts.py`; it does not own their evolution.
- Contract changes go through the integration owner (`CONTRIBUTING.md`,
  "Contract changes"); 005 may request a new revision through the host interface.
- Independently reviewed results: **closed by constitution 5.0.0** (2026-12-24). The
  independent-review gate was removed by amendment
  (`design/constitution-amendment-review-gate.md`); the owner's confirmation above
  completes the task and the record is final for this milestone.

## Evidence this record rests on

- `tools/test.sh contracts` — the shared validator and example tests pass.
- `tools/test.sh appliance` — us1 validates fixtures against the shared contract
  (`tests/appliance/us1/test_inventory.py` uses `contracts.check`).
- Fixtures: `tests/appliance/fixtures/valid/` (5) and `invalid/` (5), per T002/T003.