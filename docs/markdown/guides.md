# Guides

OpenWAF is in development. These guides describe the parts that exist, for trial and review rather than production use.

## Administrator tasks

| Task | Guide | What is missing |
| --- | --- | --- |
| Install | No guide yet | An installable Core appliance is the next milestone (see the [MVP scope](https://github.com/cyber-aus-wg/openwaf/blob/main/design/mvp-scope.md)) |
| Configure | [Administration settings](https://cyber-aus-wg.github.io/openwaf/administration/configuration.html) · [Publish a site](https://cyber-aus-wg.github.io/openwaf/protection/) | Host network and backup settings |
| Sign in and enrol | [Getting started with the portal](https://cyber-aus-wg.github.io/openwaf/administration/getting-started.html) | Publishing the first site from the portal |
| Verify | [Check your setup](https://cyber-aus-wg.github.io/openwaf/deployment/#check) | An automated site check |
| Troubleshoot | [Monitoring triage](https://cyber-aus-wg.github.io/openwaf/monitoring/triage.html) · [Portal recovery](https://cyber-aus-wg.github.io/openwaf/administration/recovery.html) | Gateway troubleshooting |
| Maintain | [Updates, backup and recovery](https://cyber-aus-wg.github.io/openwaf/maintenance/) | Scheduled updates |
| Recover | [Backup and recovery](https://cyber-aus-wg.github.io/openwaf/maintenance/recovery/) | A tested restore onto a clean machine |

## More operator material

- [Web application protection](https://cyber-aus-wg.github.io/openwaf/protection/)
- [Administration overview](https://cyber-aus-wg.github.io/openwaf/administration/) and [how it fits together](https://cyber-aus-wg.github.io/openwaf/administration/implementation.html)
- [Monitoring](https://cyber-aus-wg.github.io/openwaf/monitoring/), [operations](https://cyber-aus-wg.github.io/openwaf/monitoring/operations.html) and [how to](https://cyber-aus-wg.github.io/openwaf/monitoring/how-to.html)

## Contributor setup

For people changing OpenWAF, not installing it.

- [Set up your tools](https://cyber-aus-wg.github.io/openwaf/getting-started.html)
- [The test VM](https://cyber-aus-wg.github.io/openwaf/test-vm.html)
- [Monitoring developer notes](https://cyber-aus-wg.github.io/openwaf/monitoring/developer.html)
- Component notes: [portal](https://cyber-aus-wg.github.io/openwaf/administration/components/portal/developer.html), [management proxy](https://cyber-aus-wg.github.io/openwaf/administration/components/management/developer.html), [identity service](https://cyber-aus-wg.github.io/openwaf/administration/components/identity/developer.html)
