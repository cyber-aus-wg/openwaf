# Public website · Handoff

**Last updated**: 2026-12-22 · **Branch**: experimental · **Revision**: uncommitted

## State

Built and checked locally. Not committed, pushed or verified on the live site.

- Sources: `website/` (see its README). Output: `docs/`, listed in `website/generated.txt`.
- Tests: `tests/administration/website/`; layout check `website/check_layout.mjs`.
- `docs/README.md` updated to stop saying no operator guides exist.

## Publishing

Pages already publishes `main:/docs` and is public, although the repository is
private (checked with `gh api repos/cyber-aus-wg/openwaf/pages`: build type
`legacy`, status `built`). Merging to `main` therefore publishes this site.
`.nojekyll` turns Jekyll processing off, so Markdown is served as written;
guide addresses such as `getting-started.html` and `protection/` are generated.

Before merging:

1. The security scan report is kept in `specs/005-maintenance/`, outside the published tree.
2. Run `website/build.py` after the last guide change, then the site tests.
3. GitHub links point at `main` and fail for the public while the repository is
   private, or until the files are merged.

## Open

- The publisher logo used is `artwork/cyber-aus-wg.png`, as the group badge
  (`cyber-aus-wg-badge.png`). Confirm it is the approved CyberAus mark.
- At header size the stacked OpenWAF wordmark is small. A horizontal official
  variant would read better.
- Icons are derived from the brick ring; at 16 px only its shape is legible.
- No installation guide, supported release, Docker Hub listing or private
  security reporting channel exists; the pages say so.
- Not checked: live Pages output and MIME types, the LinkedIn destination
  (needs sign-in), screen-reader use, and browsers other than Chrome.
- The CI workflow does not run the site tests (needs Hugo).

## Claims to revisit

Each feature's status line in `website/content/features.md` reflects 002, 003
and 005 handoffs of 2026-12-22. Deployment layouts are labelled illustrative.
The current firewall renderer needs separate public and management interfaces,
so the one-interface layout relies on the private tunnel being an interface.
