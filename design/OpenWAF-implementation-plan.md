# CyberAus OpenWAF | Implementation order

**Implementation plan 0.2 · 21 December 2026 · [cyber-aus-wg/OpenWAF](https://github.com/cyber-aus-wg/OpenWAF)**

Keep the five feature IDs. Schedule the work by the earliest useful demonstration. The first milestone is a protected request with independently verifiable evidence. A working administration portal can be demonstrated in parallel.

## Selected components

Use the decisions in `OpenWAF-design.md` when generating all five specifications. The following table identifies the integration work each feature must own. Check current security fixes, licences and pinned release artefacts before deployment.

| Owner | Selection | First check on the assembled deployment |
| --- | --- | --- |
| 001 | Debian 13, Docker Engine and Compose, iptables-nft and ip6tables-nft with Docker’s iptables backend, fapolicyd and auditd | Compare actual host and forwarded traffic with the network matrix. Test protected mounts and execution coverage after restart. |
| 002 | OWASP CRS project NGINX image with ModSecurity-nginx, libModSecurity 3 and CRS 4.25.x LTS | Confirm the actual component versions, verified origin TLS, policy enforcement, independent decision records and safe rejection of a bad change. |
| 003 | Separate private NGINX, Authelia with local users and SQLite, Blazor WebAssembly, MudBlazor and Hugo | Prove password plus WebAuthn, destination roles, session revocation, denial on identity outage and offline guide access. |
| 004 | rsyslog over authenticated TLS, private Prometheus and Grafana OSS | Verify audit receipt separately from metrics and Grafana-managed alerts. Prove role restrictions via Authelia OIDC and notification delivery. |
| 005 | APT, unattended-upgrades, systemd, restic, Syft, Trivy and NuGet audit | Verify running versions, isolated recovery, signed release identity, scan coverage and remediation. |

Reserve Apache Guacamole for provider sessions in extension 006. Extension 007 will use a separate sanitised rsyslog export and centrally operated MISP for reviewed intelligence. Keep both extensions out of the first release.

## 1. First repository change

1. Establish the MIT licence for CyberAus-authored work, README, public design, AGENTS.md and the five feature specifications. Ignore private prompts and guidance before staging. Place the square source image at `artwork/logo.png`.
2. Verify the selected NGINX, ModSecurity and CRS image under Compose in a disposable deployment. Resolve the tested build by digest. Require an allow, a denial, matching decision records, upstream identity verification and safe rejection of invalid configuration. Capture the actual versions and licences. The local component check in the design is preliminary evidence.
3. Agree one sample deployment, site, inventory, access grant, decision record and pair of release manifests. Include expected results. Agree the network paths and a way to check the actual running revision. Avoid scaffolding applications for every feature.
4. Set up repeatable local and CI checks. Allow independent feature tests to run on each change. Reserve clean-host, network isolation and fault tests for a disposable deployment.

The shared examples unlock parallel work. The packaged gateway must pass its checks before real gateway integration. Other features can proceed against examples. Use a separate branch or worktree per contributor. Only 001 edits the root Compose project. Each feature supplies its own service fragments, tests and guides.

## 2. First parallel tasks

| Feature | Start immediately | First real integration |
| --- | --- | --- |
| 001 Appliance | Minimal Compose host, private origin, explicit listener bindings, isolation, readiness and installed inventory (INV-10). | Replace the stand-in listener with 002. Confirm origin isolation after restart. |
| 002 Protection | One hostname, TLS, one upstream, one policy, an ordinary transaction and an inert test denial. | Send actual decisions to 004. Reject broken policy changes while preserving the active revision. |
| 003 Administration | Responsive MudBlazor menu, sample inventory, local Hugo guides, private sign-in and destination checks. | Consume 001 inventory and publish on the management listener. Verify direct access restrictions and offline guides. |
| 004 Monitoring | Parse example events, correlate requests and record missing evidence. Prepare protected local and customer logging. | Reconcile 002 decisions with independent origin records. Add real administrator and release events as available. |
| 005 Maintenance | Create the release manifest, scanner jobs and two candidate fixtures. Test selection, rollback and recovery against a disposable service. | Exercise the updater against 001 inventory and host operations. Require the 002 functional checks before automatic activation. |
| Independent verification | Agree the Goat contract and build the Trex checks and verifier against synthetic records. | Use the same temporary IIS and Goat instance for both paths. Keep fixture controls private. |

With two contributors, pair 001 and 005 under one owner and 002 and 004 under the other. Bring 003 into the main build after the first request demonstration. With additional contributors, 003 and independent verification can begin on day one.

## 3. Integration and release order

| Order | Decision | Evidence needed to proceed |
| --- | --- | --- |
| 1 | Does protection work? | In a disposable setup, an allowed write reaches the healthy origin once. A marked denial matches the enforcing rule, produces no dispatch or origin receipt, and leaves state unchanged. Another allowed write succeeds. A gap in the records makes the result inconclusive. |
| 2 | Can the team reproduce it? | Run the full Goat comparison against the same instance, remove the reference exception, prove isolation and repeat after restart. Exercise legitimate traffic and shipped rules separately from the synthetic test. |
| 3 | Can someone else operate it? | An independent operator commissions a site using the offline guides, verifies the decision, makes and reverses a change. Check restricted access, failed sign-in, collector outage and service independence. |
| 4 | Can it maintain and recover itself? | Prove backup and clean-host restore before enabling unattended changes. Test a valid update, a signed regression, interruption and rollback. Verify active versions, access revocations, portal revision and protection after each. |
| 5 | Is the exact candidate ready? | Run SEC-01 through SEC-06. Scan, fix, rebuild, rescan and repeat relevant tests. Require current evidence for applicable P0 cases before pilot and applicable P0 and P1 before supported release. Promote verified digests. |

Stages 2 and 3 can overlap. Start backup and update testing on fixtures early. Enable automation last. On managed Debian verify metadata refresh, approved patch installation and activation, including reboot when needed. On a customer-managed host, verify the operator handoff separately. Track the Essential Eight obligations against deployment evidence.

Keep provider sessions and voluntary community reporting as later extensions. Retain local privileged access expiry and customer logging in the first release.

## 4. Feature 003 implementation

This proposal revises the earlier Hugo-only menu. Serve a standalone Blazor WebAssembly portal at `/` and Hugo-built guides at `/docs/` from the same private management NGINX service. Serve the guide paths independently of the WebAssembly fallback. Keep the recovery copy outside the appliance. No new backend is needed for a read-only catalogue.

- **Branding.** The theme colours come from the CyberAus Working Group badge, `artwork/cyber-aus-wg.png`. The product logo is `artwork/logo.png` on light surfaces and `artwork/logo-dark.png` on dark surfaces, including the app bar; `tools/artwork.py` derives it. On a changed badge, generate a reviewable palette proposal during development. Exclude transparent pixels and exterior white space from brand selection. Cluster the remaining colours, select the dominant navy and warm highlights, then derive surface, text and state variants. Keep the approved theme in source. Never require image analysis during browser startup.
- **Web project.** Place `OpenWafTheme.cs` in `src/CyberAus.OpenWAF.Web/`. Pin MudBlazor 9.16.0 for the initial build. Register MudBlazor services, initialise one theme with `OpenWafTheme.CreateTheme()` and bind it to MudThemeProvider. Offer system, light and dark settings. Bundle local assets. Use the same approved colours for the Hugo stylesheet. Keep portable inventory types in `CyberAus.OpenWAF`.
- **Navigation.** Use MudLayout, MudAppBar, MudDrawer, MudGrid and MudCard. Show getting started, configuration, implementation, recovery and installed applications. Include version, inventory generation time, native administration or local procedure, developer, operations, how-to and upstream documentation links. Each destination enforces its own permissions.
- **Responsive behaviour.** Use one column below 600 CSS pixels, two from 600 and three from 1280 when space permits. Use a temporary drawer below 960 and a persistent drawer on larger screens. Cap reading width. Allow long names to wrap. Show status in text with an icon as well as colour.
- **Tests.** Extend PORT-01 through PORT-07. Exercise Playwright Chromium at 320, 390, 599, 600, 959, 960, 1279, 1280 and 1920 CSS pixels. Check both themes, keyboard focus, 200% zoom, no page overflow, long labels, offline navigation and direct guide access when WebAssembly fails. Verify the effective computed colours on rendered components. Recheck all property names when upgrading MudBlazor.

## 5. Complete theme reference

The palette comes from the CyberAus Working Group badge, `artwork/cyber-aus-wg.png`. Sampled clusters include deep navy `#03142B`, blue `#0E2947`, gold `#F8D365`, bronze `#8D510B`, sand `#F5D18E` and ivory `#F0E6D0`. Compare the final PNG before approval. Semantic colours are design choices. Gold on navy and bronze on light surfaces keep the accent legible.

The companion C# file assigns all 67 palette properties in each mode. MudThemeProvider emits 86 palette variables plus three ripple variables. The third ripple variable, `--mud-ripple-color`, uses `--mud-palette-text-primary`. The provider reads both ripple opacities from PaletteLight, so the proposed values match across modes.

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

### Verification and source references

The theme compiled and initialised against the .NET 10 assembly from MudBlazor 9.16.0. A separate calculation checked 44 foreground and background combinations per mode, including filled controls and their variants, text, navigation and coloured text on the main surfaces. The minimum ratios were 5.29 to 1 in light mode and 6.96 to 1 in dark mode. Browser rendering and appliance acceptance remain implementation tasks.

- [MudBlazor 9.16.0 package](https://www.nuget.org/packages/MudBlazor/9.16.0)
- [Palette property definitions](https://github.com/MudBlazor/MudBlazor/blob/v9.16.0/src/MudBlazor/Themes/Models/Palette.cs)
- [Theme provider CSS generation](https://github.com/MudBlazor/MudBlazor/blob/v9.16.0/src/MudBlazor/Components/ThemeProvider/MudThemeProvider.razor.cs)
- [Responsive breakpoints](https://github.com/MudBlazor/MudBlazor/blob/v9.16.0/src/MudBlazor/Styles/abstracts/_variables.scss)
