# Advisory sources

`/etc/openwaf/advisories.json` lists the approved sources. Copy
[`sources.example.json`](sources.example.json); it is not usable as shipped. The site names
a feed owner, the location and that source's public key.

**Approved default (owner: Maryanne Lynch, decided 2026-12-25).** The approved
upstream is `https://advisories.openwaf.test/` (synthetic default, not a live
vendor feed) and the signed offline mirror is
`/var/lib/openwaf/maintenance/mirror`. A real site replaces the upstream
location and public key in `advisories.json` and keeps the feed owner
recorded here. The feed owner supplies vendor fixes and support dates for
components a scanner does not cover (see below). No production trust
reference is implied by this default: the production fingerprint is recorded
separately before promotion (008 H-13 input 2).

A source is an HTTPS location or an offline mirror folder holding:

- `advisories.json`: `source`, `publishedAt`, `expiresAt` and `advisories`, each with `id`,
  `component`, `affected` (exact versions), `severity`, `exploit`, `releasedAt`
  (vendor release, or `null`) and `fixAvailable`;
- `advisories.json.sig`: a detached Ed25519 signature over those exact bytes.

No converter from a vendor's own advisory format exists yet. Components a scanner does not
cover need the vendor's fixes and support dates from the site.

## Offline import

Copy both files into the mirror folder, then run
`systemctl start advisories.service`. A wrong signature, an older or expired feed, or a
missing file is recorded and the last good data is kept.

## Refresh and freshness

The timer runs every six hours. Coverage is incomplete after any error, after 24 hours
without success, on a signed newer feed that could not be processed, and after expiry.
An assessment made against earlier advisory data no longer counts.

## Scanner database

With a `scannerDatabase` entry the same six-hour job downloads the Trivy database, and the
Java database if `javaRepository` is given, into `TRIVY_CACHE_DIR`. Only the named OCI
repositories are used; there is no default. An offline site names a registry it mirrors.
`scanner-db.json` records the last success and error. Data older than 24 hours is flagged,
and an assessment against it is incomplete. Without the entry the site must supply the
database itself. Scans never download.
