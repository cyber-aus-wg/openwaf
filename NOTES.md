# Engineering notes

Observations, discoveries and unresolved issues. **Append only**: add new notes
at the end, never edit or remove earlier ones. If a note is superseded, add a
new note that says so and refers back by date. Format: date, feature or `repo`,
the observation, and its consequence.

## 2026-12-22

- repo · Spec Kit resolves the active feature from `.specify/feature.json`, which holds one directory and is ignored by `.specify/.gitignore`. Each checkout or worktree sets its own.
- repo · `speckit-implement` gates only on a `checklists/` folder inside the feature. The features use a single `checklist.md`, which is a post-implementation evidence review, so the gate does not apply. Do not move it into `checklists/`; unticked evidence items would stop every run.
- repo · No Spec Kit command reads `constitution-part.md`. The constitution binds each addendum by reference, so the implementer must read both.
- repo · Every specification declares dependencies on most other features. They are integration dependencies met by stand-ins, so they order integration, not the start of work.
- repo · `deploy/debian/apt/` is a 005 task target (OS-10) inside the folder 001 owns. 005 supplies the fragment and 001 integrates it.
- repo · SEC-01 in every backlog names `release-manifest.json`. One manifest exists, produced by 005; other features supply component identities.
- repo · The verifier's private-file pattern matches the guidance file only at the repository root, so a copy under `design/` passes the publication check.
- repo · `artwork/logo.png` is 1254 × 1254 RGBA. Palette derivation must exclude transparent pixels.
- repo · Tool pins in `tools/install-dev-tools.sh` are the latest upstream releases on this date; the specifications name no versions for them. Playwright Chromium is left to the browser test project so the browser matches the library version.
- repo · The previous, longer `AGENTS.md` is kept locally at `.private/AGENTS.original-2026-12-22.md` (ignored by Git).
- repo · Containers cannot stand in for the Debian host in tests of fapolicyd, auditd, host and forwarded packet paths, reboot and clean-host restore, because they share the workstation kernel. Those use `tools/replica.sh`; package-level checks may use a `debian:13` container.
- repo · The replica uses QEMU user-mode networking, reachable only through loopback forwards. It cannot represent separate client, management and origin machines; those path checks remain commissioning work.
- repo · With a single `experimental` branch, two agents working at once share one history. File ownership in `CONTRIBUTING.md` is what keeps their changes apart.
- repo · The repository checks matched private-input names only at the root, so a copy under `design/` was tracked and entered the Docker build context. Fixed; this supersedes the earlier note of this date about the pattern.
- repo · The CI run on the initial commit failed on a reading-copy filename; its log contains no secrets or personal data.
- 002 · `nginx -t` accepts a rule with an unknown operator (`@nosuchoperator`), while unknown actions, variables and directives and a missing ID are rejected. The first run of the packaged check failed on this. The site and policy validator must test rule behaviour.
- 002 · Packaged image defaults that must be overridden: no upstream verification, a catch-all `default_server`, unlimited proxy body size.
- 003 · Opaque pixels of `artwork/logo.png` quantised to 16 levels: navy #081838 84.4%, dark teal #084848 11.9%, teal #08B8A8 2.3% and #08B898 0.9%. No warm colour. The theme in the 003 plan is not verified against the logo.
- 001 · On the Debian 13 test VM the collector read 322 packages and the running kernel. With no Docker present the images source is reported as failed, so images are stale or incomplete and never "removed".
- repo · A verifier test mutated a backlog line by matching its unticked checkbox and failed once tasks were ticked. It now matches the task ID only.
- 003 · Supersedes the earlier theme note of this date: the warm palette was taken from the Working Group badge, not the product logo. The product logo measured 1.05:1 (navy) on the app bar, so dark surfaces use `logo-dark.png`.
- repo · The supplied `artwork/cyber-aus-wg.png` is RGB with a white background, without transparency.
- repo · GitHub Pages is public and serves `main:/docs` even while the repository is private. Everything under `docs/` is world-readable once merged.
- 001 · fapolicyd on Debian 13: the default `trust = debdb` ignores file trust; the `ld_so` pattern refuses `runc`; a filesystem stacked on a watched mount point, container files, scripts without an interpreter line and inline code are not checked.
- 001 · Before the fix, a started gateway answered clients on a host where nothing had been activated.
- 002 · NGINX accepts some misspelt ModSecurity operators, so validation also sends behaviour probes. CRS defaults refuse PUT, PATCH, DELETE and octet-stream bodies.
- 004 · Syslog over TCP/TLS loses records during a collector outage; the collector must accept RELP over TLS. In-flight records can be lost on forwarder restart and are replayed from reconciliation.
- 004 · A test network with a route out resolved a bare service name through the host's DNS search domain and sent one read-only request outside the rig. Test networks are now internal.
- 005 · The `openwaf-assess` timer is a daily drift check and does not meet 005's feed or assessment schedules.
- 2026-12-23 · The distroless Grafana image ignores GF_PATHS_CONFIG; set --config in the entrypoint or sign-in restrictions are silently dropped.
- 2026-12-23 · Grafana 13 slim does not bundle the Prometheus data source; the published 13.3.2 plugin carries fixable findings, so it is rebuilt and unsigned (allowed by plugin ID in grafana.ini).
- 2026-12-23 · OpenWAF maintains rebuilds of Authelia, Prometheus and the Prometheus data source until upstream ships fixes.
- 2026-12-23 · The distroless Prometheus image owns /prometheus as UID 65532. VM host tests were not rerun after the image changes.
