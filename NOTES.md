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
- 2026-12-23 · 006 expects a setup API to request activation, but activation today is a host script and no container may hold that authority. Open decision D1 in the draft constitution amendment.
- 2026-12-23 · 001: the activation request service takes no lock shared with `openwaf-assess` or a manual `activate.py`; settle before T047 installs it.
- 2026-12-23 · 001: a wizard change to an origin outside the approved network matrix is refused (ORIGIN_NOT_APPROVED), so 006 cannot add a new origin address or use a hostname origin without an operator changing the matrix first.
- 2026-12-23 · 006: drafts cannot yet be rebased onto a newer active revision.
- 2026-12-23 · 006/002: site 1.0.0 has no rate limit, exception, application profile or certificate mode.
- 2026-12-23 · 006/001/002: no interface supplies the setup API with approved origins, policies or the active revision.
- 2026-12-23 · 006/007: there is no shared schema for the setup draft; one would be needed for the 007 importer.
- 2026-12-23 · 005: Trivy findings without a signed-feed entry have no vendor release time and are due at discovery; feeds or converters carrying release times are needed.
- 2026-12-23 · 005: the maintenance jobs do not refresh the Trivy database (older than 24 hours counts as a gap) and nothing delivers their alerts yet.
- 2026-12-23 · 005/001: `ProtectSystem=strict` in the units still needs checking against Trivy's container runtime access.
- 2026-12-23 · 001: a path-activated unit needs StartLimitIntervalSec=0 or a burst of requests leaves it failed; a `*.json` directory in the inbox is now removed so it cannot retrigger the unit.
- 2026-12-23 · 001: the validator gives release files to the caller's group; the activation unit sets OPENWAF_GID=101.
- 2026-12-23 · 001: the shared admission lock is now in place (supersedes the earlier note about no shared lock).
- 2026-12-23 · Owner authorised resolving blocked issues with the agent's recommendations. R1 (005): without a signed-feed entry, a finding's vendor publication date from the scanner report starts its deadline; with none, due at discovery and flagged.
- 2026-12-23 · R2 (006): a draft moves to a newer active revision only by an explicit rebase that discards earlier validation results and shows the differences.
- 2026-12-23 · R3 (006/002): site stays at 1.0.0. The first release offers only settings the gateway enforces; rate limits and exceptions are not offered until 002 supports them; certificate mode and application profile stay in the draft.
- 2026-12-23 · R4 (001/006): the 001 host service publishes a read-only status document (approved origins, policies, active revision) that the setup API can read and not write.
- 2026-12-23 · Not covered by that authority: independent review and verification, unavailable environments, site values, legal review, rewriting Git history.
- 2026-12-23 · 006/001/002: the activation status document needs the active site configuration, policy limit defaults and maximums and trust references before the setup API can build or rebase candidates.
- 2026-12-23 · 006: a status activeRevision of null means unavailable, not "none"; a detect-mode policy must not be offered for a site requiring enforcement.
- 2026-12-23 · 005: nothing delivers maintenance alerts yet; the scanner database download is untested against a real registry.
- 2026-12-23 · 005: correction to R1 above. The scanner publication date is not the vendor release and never gives a later due time: without a signed-feed or vendor release time, due is the earlier of discovery and publication date plus the period, flagged. Signed feeds with vendor release times are still needed.
- 2026-12-23 · `tools/contracts.py` accepts a grant idle for exactly 45 days; 003 refuses it. Owner to align.
- 2026-12-23 · Playwright .NET `WaitForLoadStateAsync` can hang after a commit-time navigation; check `document.readyState` instead.
- 2026-12-23 · Editing `docs/administration/*.md` requires `website/build.py`.
- 2026-12-23 · 003: signing in does not update `lastUsedAt`, so an installed grant ends 45 days after approval until something maintains it.
- 2026-12-23 · 004: restarting `logging` while the disk queue is full loses records the discard counter does not include; reconciliation identifies them.
- 2026-12-23 · Docker gives an empty volume the ownership of the last container to mount it; a shared network namespace takes the holder's DNS settings; concurrent rebuilds of `openwaf/*:local` images can break each other's digest references.
- 2026-12-23 · R5 (004/003, under the owner's authority): the 004 identity adapter may read the identity database read-only and without a network, because the log omits successful sign-ins.
- 2026-12-23 · CRS 4.25 LTS leaves XML attribute inspection off unless `tx.crs_xml_attr_inspect=1`.
- 2026-12-23 · go-ftw ignores `override_headers`; the replica accepts any Host for its run. It once lost a log marker, so retries were raised.
- 2026-12-23 · Gateway memory rose 16 to 25 MiB in each 300 s soak; a longer soak is needed.
- 2026-12-23 · 002: the protection suite builds a browser image of about 3.6 GB; 005 should add it to the scan inventory, and CI disk and time need checking.
- 2026-12-23 · 007: the root `name: openwaf` is pinned into network and volume names, and `owaf-*` bridge names are host-wide, so Core and the appliance cannot run on one host at once (001 to decide).
- 2026-12-23 · 007: the Docker daemon here has IPv6 disabled, which blocks DCK-03. Input names and the `standard` to `baseline` profile mapping in deploy/docker are proposals.
- 2026-12-23 · 007: Core still needs the source checkout, Python, PyYAML and OpenSSL; packaging without them is T026 and T027.

- 2026-12-23 · 001/005: `ProtectSystem=strict` leaves Trivy able to read an image from the Docker runtime. The first VM run failed for another reason: the gateway image needs Trivy's Java database, and `scan.py` does not pass `--skip-java-db-update`, so Trivy tried to download it (no route; `SCANNER_ERROR`). Evidence `001-maintenance-run1/`. 005 owns the fix and the prerequisite list.
- 2026-12-23 · 001/005/002: Trivy 0.77.0 (database of 2026-12-22) reports 257 findings in the pinned gateway image, none with a fixed version: 1 critical (CVE-2026-6653, libxml2, already recorded), 33 high, 93 medium, 109 low, 21 unknown; mostly curl/libcurl, libsqlite3, libxml2, libtiff, libexpat, Kerberos and Perl packages (`001-maintenance-run1/scan-coverage-java-db.json`). Check again at every scan.
- 2026-12-23 · 002/006: no signed policy bundle carries limit defaults or maximums, so the published status says `limits: null` and 006 cannot offer a policy that needs them. Proposed: 002 adds `limits` (`defaults`, `maximums`) to the signed `settings.json` with owner-approved values. The host does not yet refuse a candidate above a maximum.
