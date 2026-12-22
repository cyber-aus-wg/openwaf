# 003 · Secure administration and documentation · Implementation plan

OpenWAF · 21 December 2026 · Management and identity engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

## First result

Render an inventory with one native console and one headless component. Check a permitted visit and a denied direct visit. Disconnect internet access and use the recovery guide without WebAssembly.

## Design and interfaces

Use a private NGINX image without the gateway modules or origin routes. Combine Authelia with a static Blazor WebAssembly application at `/` and Hugo guides at `/docs/`. Route documentation before the WebAssembly fallback. Keep the builder outside runtime. Stage a matched route and content revision and publish atomically.

**Proposed repository targets** — `src/CyberAus.OpenWAF/` contains portable inventory types and validation. `src/CyberAus.OpenWAF.Web/` owns UI, `portal/` owns inventory projection and guides, `deploy/management/` and `deploy/identity/` own routing and access. `tests/administration/` holds browser and route integration tests.

**Inputs** — 001 supplies observed inventory, network bindings and host state. Component owners provide Markdown and approved management metadata. 004 provides Grafana and collector integration. 005 stages and restores the matching portal with current revocations.

**Outputs** — Supply the private service fragment to 001, account and decision records to 004, validated portal and recovery set to 005, and identity and access tests to the site operator.

**State and migration** — Keep password hashes in the restricted user file and persistent identity data in SQLite with separate key custody. Use in-memory sessions and require fresh sign-in on restart. Store no client secrets, raw inventory or credentials in the browser bundle.

## Selected components

| Component | Settings and responsibility |
| --- | --- |
| Separate unprivileged NGINX OSS | Include the HTTP auth request module. Serve the portal at `/` and the static guides at `/docs/` with independent route handling. Authorise both through Authelia. Restrict routing to approved private hosts. Use an independent management image without the public WAF modules, rules or origin routes. |
| Authelia, local user file and SQLite | One local identity instance for this appliance. Keep password hashes in a protected file, persistent identity data in SQLite and encryption keys in protected storage. Use in-memory sessions. After restart require a fresh login. Include identity state and key recovery in 005. |
| Blazor WebAssembly, MudBlazor 9.16.0 and Hugo | Retain the read-only responsive menu, local branding and independent offline guides. Pin the Hugo builder. Publish version-matched assets and keep the builder outside the running appliance. |


## Configuration lifecycle

Use the versioned declaration and approved manifest as inputs. Keep site secrets behind protected references. Validate types, ranges, relationships and schema versions before staging. Reject conflicting or unsupported settings. Store observed state separately. A site change must preserve mandatory controls and pass the same validation as installation.

| Group | Input, default and restriction | Activation, migration and recovery |
| --- | --- | --- |
| Management, identity and roles | Default deny. Private host, TLS, time, relay, user hashes, WebAuthn relying party, exact redirects and approved group required. | Check configuration before restart. Discard sessions on identity restart. Terminate revoked grants independently of session lifetime. |
| Menu, theme and guides | Use a validated sanitised snapshot and matching local assets. Reject missing, duplicate, secret-bearing or unsafe entries. | Stage, check and publish one revision. Retain the last verified content on build failure, signal staleness and remove disallowed routes immediately. |
| Access changes | Only current approval for the actor, resource, action and period. No new privileged web service for the menu. | Check each action and terminate affected active access. Restore only current authorisations. |


## Implementation sequence

| Story | Requirement range | Build in this order | Verification |
| --- | --- | --- | --- |
| US1 | FR-003-01 to FR-003-03 | Configure Authelia, controlled recovery, sign-in, session and storage policy. Validate virtual authenticator and role cases in an isolated browser. TASK-PORT-03. Build the separate TLS service and authorised private routes. Verify sign-in loops, redirects, destination roles, origin isolation and port exposure with 001. Verify independently that loss of 003 does not disable 002. Test session termination at every actual enforcement point including the native Grafana destination. | SC-003-01 |
| US2 | FR-003-04 to FR-003-06 | TASK-PORT-01. Define strict inventory projection and fixtures. Compare against actual installation results. Reject synthetic secrets even in search and build output. TASK-PORT-02. Implement the menu, root portable types, MudBlazor theme, component pages and Hugo build. Validate the final artwork and external link labelling. TASK-PORT-04. Stage the versioned output and routes for 005. Test atomic publication, rollback and revocation despite failed generation. | SC-003-02 |
| US3 | FR-003-07 to FR-003-09 | TASK-PORT-05. Package pre-installation and recovery material separately and validate on a clean offline workstation. TASK-PORT-06. Automate PORT-01 through PORT-07 and the UI matrix, run the independent walkthrough and pass the built assets to 005 for release checks. | SC-003-03 |


## Identity and authorisation

- Use the NGINX `auth_request` integration with Authelia's internal `/api/authz/auth-request` endpoint. Rebuild trusted request metadata at the management proxy. Deny by default and require the approved administrator group with `two_factor`. Protect the portal, guides and native interfaces. Keep the sign-in endpoints reachable on the private path without creating an authentication loop.
- Require password plus WebAuthn with `selection_criteria.user_verification=required`. Disable TOTP, password-only access, passkey-only login, persistent login and self-service password reset for this profile. Do not configure a weaker second-factor fallback. Use the site's trusted time service and TLS-protected SMTP relay for enrolment. Exercise controlled recovery and re-enrolment.
- Scope the identity session to the dedicated private sign-in and portal hostname. Use separate application sessions for native consoles. Use Authelia's OIDC integration with the authorisation code flow, PKCE, exact redirects, required MFA and explicit role mapping for Grafana. Deny anonymous access, unapproved role mappings and alternate password sign-in. Check the current grant at each privileged enforcement point. A login session alone cannot enforce a lease or terminate an active connection.

The management proxy authenticates the user. Each destination must still enforce the current grant and end revoked access. A positive session test alone cannot prove this. Check abandonment, role removal and an already connected session across expiry. If the configured destination cannot implement that check, withhold the affected privilege and register the gap.

## Portal and documentation

Serve the read-only Blazor WebAssembly menu and the Hugo documentation from the same private management service. Build them separately so that an operator can open a guide directly even when the interactive menu fails. Accept web administration links only for approved HTTPS management destinations and local paths for local guides. Reject embedded credentials, tokens, query strings and unapproved schemes.

| Work order | Deliverable |
| --- | --- |
| TASK-PORT-01 | Validate the installation inventory and create one sanitised entry per managed component. Reject duplicate IDs, missing versions, unsafe links and secret-bearing input. |
| TASK-PORT-02 | Build the responsive MudBlazor menu and Hugo guides. Bundle local assets and apply the same approved colours. |
| TASK-PORT-03 | Package the unprivileged management NGINX service, private routes and Compose fragment. |
| TASK-PORT-04 | Regenerate on installation, upgrade, removal, reconfiguration, documentation change and rollback. Check local links, destinations and revisions before switching the portal and routes together. |
| TASK-PORT-05 | Ship pre-installation instructions and a separate recovery bundle covering portal, certificate, identity and configuration failures. |
| TASK-PORT-06 | Automate browser, protocol, isolation and release checks. Include generated content, dependencies, routes and the final image in security verification. |

Use `MudLayout`, `MudAppBar`, `MudDrawer`, `MudGrid` and `MudCard`. Show one column below 600 CSS pixels, two from 600 and three from 1280 where space permits. Use a temporary drawer below 960 and a persistent drawer on larger screens. Wrap long labels, constrain reading width and pair status colours with text and icons.

### Required operator content

Build with one UI service, one headless component and one optional synthetic extension. Keep authoritative procedures in `docs/`. Assemble Hugo content from the maintained guides and sanitised inventory. Use local assets, reject links escaping the approved destination and check external upstream links separately when connected.

| Destination | Minimum operator result |
| --- | --- |
| Getting started | Use the installer notes to locate the private service, establish certificate trust, enrol, publish the first site and verify a permitted request and a denial independently. |
| Configuration | Identify each setting’s source, owner, default, constraint, precedence, secret reference, reload or restart and persistence. Change a certificate, apply a scoped expiring exception and undo both changes. Include identity, logging, networking, backup and update settings. |
| Implementation | Supply a topology diagram and explain dependencies, trust, request and administration paths, updates and logs. Trace one allow and one rejection to their records. |
| Installed applications | One card per independently managed service, rule bundle or extension. Include dependencies, version, purpose, administration and four documentation destinations. Keep transitive libraries in the SBOM. |
| Recovery | Explain symptoms, log locations, support contacts, certificate and identity failures, failed reloads, emergency access, restore and post-recovery tests. Ship an independent copy. |

For each managed component link to a verified native console or label the actual command-line, file or API procedure. Include developer integration, schema, build and test instructions, operations covering health, permissions, update and recovery, a worked how-to with verification and undo, and a labelled external version-specific reference or maintained first-party documentation. Record prerequisites, role, steps, expected outcomes, likely failures and reversal for each procedure. Use original or redistributable material only.

### Front end and verification

Serve a standalone Blazor WebAssembly portal at `/` and Hugo-built guides at `/docs/` from the same private management NGINX service. Serve the guide paths independently of the WebAssembly fallback. Keep the recovery copy outside the appliance. No new backend is needed for a read-only catalogue.

- **Branding.** The theme colours come from the CyberAus Working Group badge, `artwork/cyber-aus-wg.png`. The product logo is `artwork/logo.png` on light surfaces and `artwork/logo-dark.png` on dark surfaces, including the app bar; `tools/artwork.py` derives it. On a changed badge, generate a reviewable palette proposal during development. Exclude transparent pixels and exterior white space from brand selection. Cluster the remaining colours, select the dominant navy and warm highlights, then derive surface, text and state variants. Keep the approved theme in source. Never require image analysis during browser startup.
- **Web project.** Place `OpenWafTheme.cs` in `src/CyberAus.OpenWAF.Web/`. Pin MudBlazor 9.16.0 for the initial build. Register MudBlazor services, initialise one theme with `OpenWafTheme.CreateTheme()` and bind it to MudThemeProvider. Offer system, light and dark settings. Bundle local assets. Use the same approved colours for the Hugo stylesheet. Keep portable inventory types in `CyberAus.OpenWAF`.
- **Navigation.** Use MudLayout, MudAppBar, MudDrawer, MudGrid and MudCard. Show getting started, configuration, implementation, recovery and installed applications. Include version, inventory generation time, native administration or local procedure, developer, operations, how-to and upstream documentation links. Each destination enforces its own permissions.
- **Responsive behaviour.** Use one column below 600 CSS pixels, two from 600 and three from 1280 when space permits. Use a temporary drawer below 960 and a persistent drawer on larger screens. Cap reading width. Allow long names to wrap. Show status in text with an icon as well as colour.
- **Tests.** Extend PORT-01 through PORT-07. Exercise Playwright Chromium at 320, 390, 599, 600, 959, 960, 1279, 1280 and 1920 CSS pixels. Check both themes, keyboard focus, 200% zoom, no page overflow, long labels, offline navigation and direct guide access when WebAssembly fails. Verify the effective computed colours on rendered components. Recheck all property names when upgrading MudBlazor.

### MudBlazor palette contract

The 67 properties below cover both modes. Check all generated palette and ripple variables, including `--mud-ripple-color` from the primary text colour. Verify that both ripple opacities also render as intended in dark mode. These values are development inputs. Verify them against `artwork/cyber-aus-wg.png`, the WCAG 2.2 AA contrast check (`tools/test.sh branding`) and the pinned library. Commit the approved light and dark theme and compare computed CSS on the menu and guides. Log any unavailable property as a compatibility issue.

| C# property | Light | Dark | CSS output or effect |
| --- | --- | --- | --- |
| Black | #040912 | #040912 | `--mud-palette-black` |
| White | #FFFFFF | #FFFFFF | `--mud-palette-white` |
| Primary | #0E2947 | #F8D365 | `--mud-palette-primary`, `--mud-palette-primary-rgb`, `--mud-palette-primary-hover` |
| PrimaryContrastText | #FFFFFF | #03142B | `--mud-palette-primary-text` |
| Secondary | #8D510B | #98C9FF | `--mud-palette-secondary`, `--mud-palette-secondary-rgb`, `--mud-palette-secondary-hover` |
| SecondaryContrastText | #FFFFFF | #03142B | `--mud-palette-secondary-text` |
| Tertiary | #445C75 | #F5D18E | `--mud-palette-tertiary`, `--mud-palette-tertiary-rgb`, `--mud-palette-tertiary-hover` |
| TertiaryContrastText | #FFFFFF | #03142B | `--mud-palette-tertiary-text` |
| Info | #095B94 | #76D5FA | `--mud-palette-info`, `--mud-palette-info-rgb`, `--mud-palette-info-hover` |
| InfoContrastText | #FFFFFF | #03142B | `--mud-palette-info-text` |
| Success | #126549 | #72DEAD | `--mud-palette-success`, `--mud-palette-success-rgb`, `--mud-palette-success-hover` |
| SuccessContrastText | #FFFFFF | #03142B | `--mud-palette-success-text` |
| Warning | #974000 | #FFAD78 | `--mud-palette-warning`, `--mud-palette-warning-rgb`, `--mud-palette-warning-hover` |
| WarningContrastText | #FFFFFF | #03142B | `--mud-palette-warning-text` |
| Error | #A42239 | #FF97A8 | `--mud-palette-error`, `--mud-palette-error-rgb`, `--mud-palette-error-hover` |
| ErrorContrastText | #FFFFFF | #03142B | `--mud-palette-error-text` |
| Dark | #03142B | #040912 | `--mud-palette-dark`, `--mud-palette-dark-rgb`, `--mud-palette-dark-hover` |
| DarkContrastText | #FFFFFF | #FFFFFF | `--mud-palette-dark-text` |
| TextPrimary | #03142B | #FFF8E8 | `--mud-palette-text-primary`, `--mud-palette-text-primary-rgb` |
| TextSecondary | #445870 | #C2CDDA | `--mud-palette-text-secondary`, `--mud-palette-text-secondary-rgb` |
| TextDisabled | #687789 | #94A7BA | `--mud-palette-text-disabled`, `--mud-palette-text-disabled-rgb` |
| ActionDefault | #1E3147 | #F0E6D0 | `--mud-palette-action-default`, `--mud-palette-action-default-hover` |
| ActionDisabled | #687789 | #94A7BA | `--mud-palette-action-disabled` |
| ActionDisabledBackground | #E8EDF2 | #233952 | `--mud-palette-action-disabled-background` |
| Background | #FAF8F3 | #03142B | `--mud-palette-background` |
| BackgroundGray | #F0EDE6 | #040F20 | `--mud-palette-background-gray` |
| Surface | #FFFFFF | #0F2338 | `--mud-palette-surface`, `--mud-palette-surface-rgb` |
| DrawerBackground | #FFFFFF | #0B1C31 | `--mud-palette-drawer-background` |
| DrawerText | #03142B | #FFF8E8 | `--mud-palette-drawer-text` |
| DrawerIcon | #0E2947 | #F8D365 | `--mud-palette-drawer-icon` |
| AppbarBackground | #03142B | #040912 | `--mud-palette-appbar-background` |
| AppbarText | #FFF8E8 | #F0E6D0 | `--mud-palette-appbar-text` |
| LinesDefault | #CCD5DF | #344961 | `--mud-palette-lines-default` |
| LinesInputs | #728094 | #8095AB | `--mud-palette-lines-inputs` |
| TableLines | #D6DEE5 | #344961 | `--mud-palette-table-lines` |
| TableStriped | #F6F8FA | #142C43 | `--mud-palette-table-striped` |
| TableHover | #F4EBD8 | #233952 | `--mud-palette-table-hover` |
| Divider | #CCD5DF | #344961 | `--mud-palette-divider`, `--mud-palette-divider-rgb` |
| DividerLight | #E8EDF2 | #1E3147 | `--mud-palette-divider-light` |
| Skeleton | #D9E0E8 | #2F455E | `--mud-palette-skeleton` |
| PrimaryDarken | #03142B | #DD9B27 | `--mud-palette-primary-darken` |
| PrimaryLighten | #1A426A | #FFE8A5 | `--mud-palette-primary-lighten` |
| SecondaryDarken | #663806 | #70ADE8 | `--mud-palette-secondary-darken` |
| SecondaryLighten | #995E18 | #C3DFFF | `--mud-palette-secondary-lighten` |
| TertiaryDarken | #29445C | #DBA95B | `--mud-palette-tertiary-darken` |
| TertiaryLighten | #4A6781 | #F4E1A5 | `--mud-palette-tertiary-lighten` |
| InfoDarken | #06406B | #41BAE5 | `--mud-palette-info-darken` |
| InfoLighten | #15699D | #A5E4FF | `--mud-palette-info-lighten` |
| SuccessDarken | #064734 | #42BA89 | `--mud-palette-success-darken` |
| SuccessLighten | #187459 | #A2F0CB | `--mud-palette-success-lighten` |
| WarningDarken | #702C00 | #F18C51 | `--mud-palette-warning-darken` |
| WarningLighten | #A84D07 | #FFCBA7 | `--mud-palette-warning-lighten` |
| ErrorDarken | #801A2C | #FA748A | `--mud-palette-error-darken` |
| ErrorLighten | #BA334A | #FFB9C4 | `--mud-palette-error-lighten` |
| DarkDarken | #040912 | #02060C | `--mud-palette-dark-darken` |
| DarkLighten | #1E3147 | #1E3147 | `--mud-palette-dark-lighten` |
| BorderOpacity | 1.0 | 1.0 | `--mud-palette-border-opacity` |
| HoverOpacity | 0.07 | 0.1 | Alpha for the nine hover variables |
| RippleOpacity | 0.12 | 0.12 | `--mud-ripple-opacity` |
| RippleOpacitySecondary | 0.22 | 0.22 | `--mud-ripple-opacity-secondary` |
| GrayDefault | #748599 | #748599 | `--mud-palette-gray-default` |
| GrayLight | #B7C3D0 | #B7C3D0 | `--mud-palette-gray-light` |
| GrayLighter | #E8EDF2 | #E8EDF2 | `--mud-palette-gray-lighter` |
| GrayDark | #445870 | #445870 | `--mud-palette-gray-dark` |
| GrayDarker | #1E3147 | #1E3147 | `--mud-palette-gray-darker` |
| OverlayDark | rgba(3,20,43,0.68) | rgba(3,20,43,0.68) | `--mud-palette-overlay-dark` |
| OverlayLight | rgba(250,248,243,0.78) | rgba(250,248,243,0.78) | `--mud-palette-overlay-light` |

## Integration and verification

Use xUnit, Playwright Chromium, Hugo, NGINX configuration checks, curl and OpenSSL. Exercise both installation profiles with a safe inventory projection, valid and expired grants, role changes and an offline guide set. Include a duplicate component, unsafe link, expired session, stale menu and missing guide. Observe private browser and direct requests, the external denied path, destination authorisation, rendered assets and a separate recovery copy. Confirm no public origin or control access.

Verify enrolment, denied and expired access, private routes and guide revisions with an independent operator. Obtain customer endpoint policy records.

Record time, platform, actual revisions and result references against [each case](spec.md). Re-run affected checks after every correction. Apply the [shared evidence rules](../acceptance.md) and the [control assignments](../control-matrix.json).

## Constitution review

Use the read-only WebAssembly client with the root shared assembly and local guides. Private NGINX, Authelia and each native interface enforce access. No custom API is required. The design is consistent with the supplied project conventions and [feature principles](constitution-part.md). Recheck against the checkout before implementation and after integration. A planned test provides no evidence of execution.

## Commissioning inputs

**NEEDS CLARIFICATION** — The identity administrator supplies the management hostname, jump path, trusted time, SMTP relay, role mapping, issuer, allowed redirects and recovery authority. Verify how each native application ends a session on revocation. The artwork owner supplies the final square PNG.

Use synthetic values in isolated fixtures. Record actual decisions under site custody. Never copy a fixture address or trust relationship into an installation.
