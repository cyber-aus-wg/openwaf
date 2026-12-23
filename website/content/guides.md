# Guides

OpenWAF is in development. These guides describe the parts that exist, for trial and review rather than production use.

## Administrator tasks {#administrators}

| Task | Guide | What is missing |
| --- | --- | --- |
| Install | No guide yet | There is no installable release |
| Configure | [Administration settings](page:administration/configuration.html) · [Publish a site](page:protection/) | Host network and backup settings |
| Sign in and enrol | [Getting started with the portal](page:administration/getting-started.html) | Publishing the first site from the portal |
| Verify | [Check your setup](page:deployment#check) | An automated site check |
| Troubleshoot | [Monitoring triage](page:monitoring/triage.html) · [Portal recovery](page:administration/recovery.html) | Gateway troubleshooting |
| Maintain | [Updates, backup and recovery](page:maintenance/) | Scheduled updates |
| Recover | [Backup and recovery](page:maintenance/recovery/) | A tested restore onto a clean machine |

## More operator material {#operators}

- [Web application protection](page:protection/)
- [Administration overview](page:administration/) and [how it fits together](page:administration/implementation.html)
- [Monitoring](page:monitoring/), [operations](page:monitoring/operations.html) and [how to](page:monitoring/how-to.html)

## Contributor setup {#contributors}

For people changing OpenWAF, not installing it.

- [Set up your tools](page:getting-started.html)
- [The test VM](page:test-vm.html)
- [Monitoring developer notes](page:monitoring/developer.html)
- Component notes: [portal](page:administration/components/portal/developer.html), [management proxy](page:administration/components/management/developer.html), [identity service](page:administration/components/identity/developer.html)
