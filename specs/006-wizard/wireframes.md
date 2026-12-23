# 006 · Text wireframes and page contracts

These frames describe reading order, labels and available actions. Brackets denote controls, parentheses denote single selection and braces denote values supplied by the appliance. One card is visible at a time. Use the existing logo, current theme and MudBlazor. The prototype is a visual reference. Its fake success, demo shortcuts, initial step and session-only state must never ship.

## Desktop · 960 CSS pixels and above

```text
APP BAR     [OpenWAF logo]  Setup wizard                 [Theme]  [Help]

DRAWER · 280–320 px             MAIN · centred card up to 760 px
Setup progress                  STEP 3 OF 7
✓  Welcome                      Your website
✓  Secure OpenWAF                Tell us where to send approved requests.
3  Your website  ← current       Public hostname
4  Certificates                 [ www.example.com.au                       ]
5  Protection                   Internal server                 HTTPS port
6  Review                       [ 192.168.1.50                ] [ 443      ]
7  Activate                     Application type
                                [ Standard website                      ▾ ]
                                [ Test connection ]
                                [ Advanced settings                     ▸ ]
                                [ ← Back ]                     [ Continue → ]
✓  Draft saved
```

## Phone · 320–599 px and tablet · 600–959 px

```text
FORM                              MENU OPEN
[☰] OpenWAF       3 of 7  [?]       [☰] OpenWAF       3 of 7  [?]
[progress 3/7]                    Setup progress          [Close]
STEP 3 OF 7                       ✓  Welcome
Your website                      ✓  Secure OpenWAF
Tell us where to send             3  Your website  ← current
approved requests.                4  Certificates
Public hostname                   5  Protection
[ www.example.com.au        ]     6  Review
Internal server                   7  Activate
[ 192.168.1.50              ]
HTTPS port                        [Theme]  [Local help]
[ 443                       ]     ✓  Draft saved
Application type
[ Standard website        ▾ ]
✓ Connection verified
HTTPS · Certificate trusted
[ Test again ]
[ Advanced settings       ▸ ]
[ ← Back ]       [ Continue → ]
```

Use one layout and one live navigation tree. At 600px add a raised card and fluid gutters. At 960px reserve the drawer width exactly once. When the card’s content area reaches 30rem, put server and port on one line. Let the remaining fields wrap naturally. Use a full-height scrollable temporary drawer with focus containment, backdrop and Escape dismissal. Return focus on dismissal. On step selection focus the new heading. At 320px move secondary actions under the menu instead of shrinking touch targets. Support dark, light and system themes.

## Page sequence

`Pages/Setup.razor` owns `/setup` and `/setup/{Step}`. Use the stable slugs below. Restore the last authorised draft on entry. One `SetupViewModel` owns the draft, expected active revision, operation ID, version of each test result, save state and return target. `SetupStepViewModel` describes position, label, access and completion separately. Cards bind to typed portions of this draft. Do not recreate the draft when the drawer changes mode.

### 1 · welcome · WelcomeStep / WelcomeViewModel

```text
Welcome to OpenWAF
Protect your first website.
Have the public name and internal server address ready.
[ Get started → ]                       [ Setup guide ]
Returning user only
{Website} · {last saved time}            [ Resume setup ]
[ Start again… ]
```

A new installation opens here. Resume requires the same authorised owner. Starting again confirms draft loss only. It cannot reset an active site, regenerate keys or reopen enrolment. After commissioning, “Add website” starts at step 3 with administrator access already verified.

### 2 · secure · AdministratorStep / AdministratorViewModel

```text
Secure OpenWAF
1  Verify this appliance                    [ How to check ]
   {private hostname} · {fingerprint verified on host}
2  Claim this installation                   [ Enrolment token ]
3  Create administrator                     [ Continue securely ]
4  Register security key or passkey          [ Register ]
5  Confirm recovery method                   [ Check recovery ]
[ ← Back ]                                   [ Sign in & continue → ]
```

Show the next incomplete action and a short completed summary for each earlier action. The fingerprint must be compared over an independent channel. Establish trust and the final management hostname before entering credentials or registering WebAuthn. Use the identity provider's supported enrolment surface. The token is short-lived, single-use, never in the URL and cannot authorise configuration. Close bootstrap permanently after claim. An expired token offers instructions for local reissue. A returning administrator sees account status and sign-in, never a fresh claim form.

### 3 · website · WebsiteStep / WebsiteViewModel

Use the desktop and mobile frames above. Accept a hostname or pasted HTTPS origin. Parse scheme, host and optional port visibly. Reject credentials, ambiguous ports and unsupported paths. Offer port 443 with manual override, DNS name or approved IPv4/IPv6 origin, and an optional friendly display name derived from the public hostname. Label the public hostname with “What visitors type” and internal server with “Where your application runs”.

```text
Advanced settings
Server certificate name    [ web01.example.com.au ]
Trust source                [ System trust / Approved internal CA ▾ ]
Trusted proxies             [ None ] [ Select approved source ]
Connection limits           [ Use site defaults ▾ ]
```

Derive the expected name from an approved DNS origin or verified operator input. For an IP require a matching IP certificate or explicit expected name. Avoid silent trust-on-first-use. Show only supported application profiles. Generic HTTPS is the fallback. Offer ASP.NET Core, IIS / ASP.NET Framework or REST API only with matching validated policy and probes. Preserve the internal address when a test fails. “The server answered, but its certificate does not match. Check the server certificate name.” Actions are **Review name**, **Test again**, **Technical details**. Never offer “Ignore certificate errors”.

### 4 · certificates · CertificateStep / CertificateViewModel

```text
How should visitors connect?
(●) Automatic · Let’s Encrypt             Recommended for public sites
    [ HTTP challenge / DNS challenge ▾ ] [ Contact email ]
    {specific DNS or port instructions}   [ Check prerequisites ]
( ) Use an existing certificate           [ Search by hostname ▾ ]
( ) Import a certificate                  [ Choose chain ] [ Choose key ]
( ) Private website                       [ Internal CA / Self-signed ▾ ]
{covered names} · {issuer} · {expires} · {renewal status}
[ ← Back ]                                [ Continue → ]
```

Only expand the selected method. A valid matching installed certificate takes precedence on edits. Request issuance only after explicit choice. Show a copy action for a public DNS record and status for propagation, pending issuance, retry and expiry. HTTP-01 needs a reachable challenge path on port 80. DNS-01 needs an approved provider integration or guided manual record entry. Explain manual renewal obligations. Private trust must be explicit. An initial self-signed management certificate cannot be selected as automatic public fallback. Allow Save and exit during issuance. Import material through a dedicated protected operation and keep only its reference.

### 5 · protection · ProtectionStep / ProtectionViewModel

```text
Choose protection
(●) Standard      Recommended for most websites
( ) Enhanced      Test compatibility with your application first
( ) Custom        [ Choose an approved signed policy ▾ ]
[ Advanced settings ▸ ]
    Upload limit      [ Profile default ▾ ] [ Custom size + units ]
    Request rate      [ Profile default ▾ ] [ Rate ] [ Burst ]
    Exceptions        [ Review ] [ Request exception ]
[ Restore profile defaults ]                [ Continue → ]
```

Only enable options backed by a supported policy. Surface effective values and units. A request for a scoped exception records site, route, rule, reason, approver and expiry. Wait for independent approval and a valid signed candidate. Keep policy signing keys off the gateway. Detection-only is limited to a replica. Keep Back available on every editable step.

### 6 · review · ReviewStep / ReviewViewModel

```text
Review your website
Public address       www.example.com.au                 [ Edit ]
Internal server      web01.example.com.au · HTTPS 443   [ Edit ]
Certificate          {issuer and expiry}                [ Edit ]
Protection           Standard · Blocking                [ Edit ]
[ Show changes from the active version ▸ ]
{unresolved items with links to their fields}
[ ← Back ]                             [ Verify configuration → ]
```

Edit opens the relevant card. Cancel restores its snapshot. Save returns to Review or the earliest newly invalid step. Show changed values and derived defaults. Give repeated Edit buttons distinct accessible names. No raw secrets appear here.

### 7 · activate · VerificationStep / VerificationViewModel

```text
Verify and activate
✓ Configuration and signatures
✓ Server connection and certificates
✓ Allowed request reached the intended test origin
… Expected denial and independent receipt check
○ Audit delivery
[ View details ]  [ Retry failed check ]  [ Back to review ]
                                           [ Activate protection ]
```

Use Pending, Running, Passed, Failed, Inconclusive and Unavailable text as applicable. Real integration checks belong to the replica and approved read-only checks to the installed system. Bind results to the exact candidate. Disable activation until all applicable prerequisites pass. Explain who must resolve an unavailable external check. Confirm a change on an existing site with a concise impact summary. On interruption recover the operation by ID. A failed activation reports the effective revision and whether rollback or isolation occurred. Never automatically resubmit.

### Outcome · complete · CompletionView / CompletionViewModel

```text
Configuration applied
{website} · {active revision}
Next steps
[ Check DNS ]   [ Check origin restrictions ]   [ Verify traffic ]
{Awaiting traffic / Verified traffic / Attention required}
[ Add another website ]                          [ Open components ]
```

This screen is outside the seven-step count. Show “Protection verified” only after independent evidence. Linking back to the installed components page must work even if no dashboard is present.

## Shared interaction rules

Use one primary action, contextual local help and inline error recovery. Keep Advanced settings collapsed unless invalid. Save safe draft fields on change and await confirmed persistence on navigation. Display Saving, Saved, Save failed or Changed elsewhere. Offer Retry or Compare changes. Never discard edits silently. Exclude tokens, keys, passwords and raw requests from drafts and browser storage. Honour browser Back and Forward with the same guards as the timeline. Keep Save and exit reachable when signed in. Leave a failed form usable with its values intact. Disable duplicate operations while pending and clear stale success indicators immediately.
