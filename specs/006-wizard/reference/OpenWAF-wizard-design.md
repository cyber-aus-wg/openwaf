# OpenWAF · Setup wizard

Feature 003 · Proposed design for the management application

One routed page, one draft, seven numbered cards and a completion view. Desktop and mobile share components and view models. The accompanying [interactive preview](OpenWAF-wizard.html) opens on the website card to match the mockups. Select Welcome and Start a fresh demo to try the whole sequence. It simulates checks, uses sample data and deliberately accepts no real credentials. Reload resets it.

## Layout contract

Use [wizard.css](wizard.css) as the responsive reference. The HTML preview embeds the same CSS. In the app put the file in `src/CyberAus.OpenWAF.Web/wwwroot/` and load after `app.css` in `wwwroot/index.html`. All selectors are local to `.ow`. Bind `data-dark` to the existing resolved theme, including system preference. Map the preview accent and status tokens to verified accessible theme colours. Use the repository logo.

| Available width | Navigation | Card and controls |
| --- | --- | --- |
| 320–599 CSS px | Menu opens the timeline over the form. Show step count and slim progress. Hide the small mark below 360 if the wordmark needs space. | One continuous surface with safe-area gutters. Drop the outer card border and shadow. |
| 600–959 px | Same temporary drawer. | Centre a raised card. Let the content width determine the origin row. |
| 960 px and up | Persistent 280–320 px timeline beneath app bar at standard font size. | Main region takes remaining space. Card stops growing at 760 px. |
| Short landscape | Let the app bar scroll away. | Keep actions in document flow and allow vertical scrolling. |

The layout has two independent thresholds. The viewport determines the drawer. The card’s inner width determines its fields. The origin address and port share a row from 30rem of available content. At 960px the drawer appears and reduces space again. A container query handles that transition automatically.

- Use `minmax(0,1fr)` for the main track and `min-width:0` on field wrappers. Long names wrap in summaries. Editable values scroll inside their inputs. Never mask page overflow with a global overflow rule.
- Use `clamp()` for gutters, heading size and card padding. Use intrinsic height, a 100dvh minimum with a 100vh fallback, 44px minimum action targets at standard text size, 16px input text and bottom safe-area padding. Let status and action rows wrap when zoomed.
- Keep Back and the primary action after the fields. Avoid viewport-fixed actions over an on-screen keyboard. Set focus on the heading after navigation and the first invalid field on error. Open collapsed settings containing errors before focusing.
- A temporary drawer traps focus, closes via Escape, backdrop or selection and returns focus to the opener on dismissal. Choosing a step focuses that step’s heading. Preserve the draft when rotating or crossing the breakpoint. Only one timeline should appear in the accessibility tree.
- Use a labelled navigation region. Show checks, numbers and text. Mark the current item with `aria-current="step"`. Announce verification changes through a polite live region. Give errors explicit text and link them to their fields. Avoid announcing every autosave.

## Applying this to MudBlazor

The existing `Layout/MainLayout.razor` already supplies theme, app bar, responsive drawer and content. The existing `Pages/Home.razor` is the installed-component catalogue. Preserve it and the independent Hugo routes.

For production, add a setup mode to the existing layout, selected from the current route. Replace its menu content with `SetupTimeline` and switch its main container to an unpadded wizard host. Keep the existing theme and popover providers. The prototype's CSS grid, sticky header, rail and native dialog are standalone equivalents of the MudBlazor shell. **Choose one owner for positioning.** When retaining MudLayout, apply `.ow` at a setup wrapper, use the override below, and let MudBlazor own app-bar offset, responsive drawer width and overlay. Never add a second drawer-width margin.

```css
/* Load after wizard.css, only for the MudLayout integration.
   Wrapper contains the existing MudLayout. Attach ow-main to a
   div INSIDE MudMainContent, leaving its own padding intact. */
.ow.ow-mud { display:block; grid-template-columns:none; }
.ow.ow-mud .ow-card { color:var(--ink); }
```

| Component | Implementation |
| --- | --- |
| `MudAppBar` | Existing branding plus progress, theme and help. Use existing menu button below Md. Apply inner styling only. |
| `MudDrawer` | Responsive, Md breakpoint, clipped below app bar. Bind its open state once. Align drawer width through existing Mud theme layout settings. |
| `SetupTimeline.razor` | One-sided vertical MudTimeline with a labelled button per item. Map state to a check, number, progress or warning. Use the preview's list and dot rules only for a custom timeline implementation. |
| `SetupCard.razor` | Common wrapper for heading, form, errors and actions. Apply `ow-card` to the card and `ow-stack` to its field group. Avoid duplicate MudCardContent padding. |
| `WebsiteStep.razor` | Use `ow-origin` on a wrapper containing full-width outlined MudTextField and MudNumericField. Use MudSelect for profiles. Apply text-field styling via MudBlazor parameters. The native `ow-field` and `ow-control` rules illustrate the preview equivalents. |
| `SetupActions.razor` | Shared row with secondary Back and one primary command. Disable duplicate submission and expose busy state. |

## Page sequence and view models

Use `Pages/Setup.razor` with `@page "/setup"` and `@page "/setup/{Step}"`. Route slugs are stable. Resolve `/setup` to the last valid step. Keep the active page inside `Components/Setup/`. Use an explicit allow-list for slugs. Handle links to unmet prerequisites with a short explanation and the earliest required step. Keep public site visitors away from these management routes.

| Route under /setup | View and view model | State and actions | Exit condition |
| --- | --- | --- | --- |
| `welcome` | `WelcomeStep` · `WelcomeViewModel` | Mode, draft summary, prerequisites. Start or resume. | A usable draft is selected. |
| `secure` | `AdministratorStep` · `AdministratorViewModel` | Bootstrap eligibility, management trust, enrolment progress, recovery confirmation. Begin enrolment and confirm sign-in through the identity service. | Server confirms administrator access and verified second factor. |
| `website` | `WebsiteStep` · `WebsiteViewModel` | Public hostname, internal server, HTTPS port, expected TLS name, trust reference, application profile, last connection result. Test connection. | Valid fields and a current successful result for this origin. |
| `certificates` | `CertificateStep` · `CertificateViewModel` | Provisioning method, public names, selected certificate reference, domain validation status, expiry. Request, import or select. | Correct, usable certificate for the intended scope. Pending issuance is resumable. |
| `protection` | `ProtectionStep` · `ProtectionViewModel` | Supported signed policy reference, limits and compatibility warnings. Select policy and validate. | Policy and options are supported for the selected application. |
| `review` | `ReviewStep` · `ReviewViewModel` | Derived summary, outstanding checks, changes from current deployment. Edit a section or begin verification. | The saved revision is complete and unchanged. |
| `activate` | `VerificationStep` · `VerificationViewModel` | Operation ID, checks, status, failed steps, retry and activation result. Verify, then explicitly activate. | Server confirms the expected revision is active. Failure preserves the previous eligible configuration or isolation. |
| `complete` | `CompletionView` · `CompletionViewModel` | Applied revision, DNS and origin restriction actions, observed traffic status. Return to catalogue or add a website. | Unnumbered outcome screen. Only show protection confirmed after independent evidence. |

A subsequent Add website starts at Website after authorisation. Keep Welcome and Secure OpenWAF marked complete for that workflow. Reuse the same website, certificate and policy views for an existing site. Show a credential-free summary and the proposed changes on Review.

### State ownership

- `SetupViewModel` owns one wizard instance per draft. It holds mode, current step, draft ID, expected active revision, draft revision, dirty state, save state, current operation ID, return target, validation errors and the derived step list. Keep this instance across step changes. Reset on logout or a different draft. Never use a static singleton.
- `SetupStepViewModel` describes each timeline entry with ID, title, ordinal, state, reason and navigation eligibility. Both drawer and progress use the same list. State values are Pending, Current, Running, Complete, Attention and Failed. Keep current selection distinct from validation outcome so a selected step can also report an error.
- Each card edits its portion of the typed draft. Review projects from that draft. It never keeps a second editable copy. Drawer visibility, expanded panels, theme and focus belong to the UI. Keep the edited portion isolated until Save succeeds or Cancel restores it.
- Keep serialisable data and portable validators directly in `CyberAus.OpenWAF`. Reuse existing types and schema names. Keep view models in `CyberAus.OpenWAF.Web`. Only server services in `CyberAus.OpenWAF.Api` may perform validation against real infrastructure or activate changes.
- Persist safe draft values and protected references only. Exclude credentials, tokens, private keys, raw diagnostic output and identity challenges from draft JSON, URLs, browser persistence and normal logging. Bootstrap progress must come from the server.

### Navigation and failure rules

1. On initial load recover the authorised draft and any active operation. Recompute eligibility. Browser Back, Forward, refresh and deep links use the same guards as the timeline.
2. Debounce non-sensitive edits and save immediately on Continue. Show Saving, Saved or Save failed. An older save response cannot overwrite later edits. On revision conflict offer reload and comparison. Never silently replace another administrator's work.
3. Editing origin address, port, expected identity or trust invalidates the connection result. Editing the public hostname invalidates certificate coverage and relevant site checks. A policy change invalidates policy checks. Every material edit invalidates final verification. Keep unrelated values.
4. Review → Edit opens the selected card. Save returns to Review if prerequisites still hold, otherwise visit the earliest affected step. Cancel restores the prior snapshot. Returning to a completed step alone does not invalidate it.
5. Verify the exact immutable candidate. Bind results to its revision. Ignore stale asynchronous responses. Display each check individually. A retry repeats the failed operation safely. Do not repeat activation after refresh. Query the existing operation by ID first.
6. After activation distinguish configuration applied, traffic observed and protection independently verified. Never infer success from a green health check alone. Failure copy explains what happened, what stayed active and what the user can do next.

## TDD and parallel delivery

1. **Shared data first.** Test valid and invalid fixtures, JSON round trips against existing schemas, omitted defaults, required fields, secret exclusion and cross-field validation. Go green before splitting the work.
2. **UI stream.** Build view models against a fake client. Test navigation, invalidation, stale results and recovery with xUnit, then card rendering and events with bUnit. Use an isolated demo client only in tests. No live operation may return a simulated pass.
3. **Service stream.** Test required calls, forbidden calls, order and counts. Authorise, compare current revision, validate, stage, preserve rollback state, activate once, verify effective state and audit. A refused request performs zero activations. A failed switch triggers eligible recovery or isolation.
4. **API after services.** Expose thin Minimal API handlers for draft read/write, origin check, certificate action, candidate verification, activation and operation status. Test actual HTTP validation, current grants, CSRF protection for cookie sessions, conflicts, idempotent retries and redaction. Restrict connection tests to authorised site targets. Replace the UI fake with the real client.
5. **Browser and integration.** Test at 320, 390, 599, 600, 959, 960, 1279, 1280 and 1920 CSS pixels, short landscape and 200% zoom. Exercise both themes, long hostnames, touch, keyboard, drawer focus, errors, lost connectivity, refresh during saving or activation and a complete clean setup. Assert no document horizontal overflow and no obscured actions. Use an isolated appliance to check the effective revision and independent receipts.

The interactive reference is a layout and interaction prototype. It starts at step three, has a simulated administrator and uses a session-only in-memory draft. The production persistence, security, certificate and network behaviours above are implementation requirements.
