# Protect your websites, apps and APIs

**Free and open source** · In development

OpenWAF is a web application firewall (WAF) you run on your own infrastructure. It sits in front of your web servers and checks incoming requests for signs of an attack.

**OpenWAF is in development and has no release.** It is not validated for production, so do not place it in front of a live application. Parts of it run in tests; the appliance you would install is planned.

[Explore deployment options](https://cyber-aus-wg.github.io/openwaf/deployment/) [View on GitHub](https://github.com/cyber-aus-wg/openwaf)

**Diagram: How OpenWAF sits between visitors and your servers.** Visitors connect to OpenWAF. It checks each request and forwards permitted traffic to the right website, app or API. Administrators manage OpenWAF over a separate private connection.

- Internet sends web requests to OpenWAF.
- OpenWAF forwards permitted requests to the Website, the Web API or the Web application.
- The Administrator reaches OpenWAF by a private connection only.
- There is no direct path from the Internet to the servers or to the administration portal.

## How it works

A *reverse proxy* receives requests on behalf of a web server. In OpenWAF, the NGINX web server receives each request and passes it through ModSecurity, an inspection engine, using the OWASP Core Rule Set, a maintained collection of attack-detection rules. A permitted request goes on to the server you configured. A blocked one is refused and never reaches it.

This only protects you if visitors cannot reach your server some other way. Your firewall and network must allow the server to accept web requests from OpenWAF only. See [how to check your setup](https://cyber-aus-wg.github.io/openwaf/deployment/#check).

## Planned features: what OpenWAF helps you do

Nothing here is released. Each item says how far it has got.

### Block common web attacks

Check what people submit through forms, links and APIs. Stop requests that match known attack patterns before they reach your application.

**How it works.** NGINX passes each request through ModSecurity, which applies the OWASP Core Rule Set 4.25. For example, text typed into a search box that is shaped to change a database query matches a rule, and the request is refused with status 403. A policy can also run in detection mode, which records the match but still lets the request through; that mode is for trials, not protection. No rule set detects every attack. The default rules also refuse some things real applications use, such as PUT and DELETE requests, until you permit them.

*Status: built, and tested against stand-in servers only.* [Protection guide](https://cyber-aus-wg.github.io/openwaf/protection/)

### Protect several sites from one place

Put your public website, customer portal and API behind one OpenWAF installation.

**How it works.** The domain name a visitor asks for, such as `www.example.com` or `api.example.com`, selects the destination server. A name you have not configured is refused. The encrypted (TLS) connection from the visitor is one check; OpenWAF separately verifies the certificate and name of your server before sending anything to it. WebSocket connections are not supported.

*Status: built, and tested against stand-in servers only.* [Protection guide](https://cyber-aus-wg.github.io/openwaf/protection/)

### Find out why a request was blocked

When a customer reports a failed submission, find the affected site and the check that stopped it.

**How it works.** Every response carries a request ID. The gateway's log line for that ID records the site, the client address, the request method, the status and which policy revision decided. For a block, the audit record with the same ID names the rule. An authorised operator reads these from the gateway logs; request bodies are not recorded, although a rule message can quote the text that matched, so keep the logs restricted. Showing these records on monitoring screens is planned.

*Status: log records built and tested; no operator screen yet.* [Monitoring guide](https://cyber-aus-wg.github.io/openwaf/monitoring/)

### Keep legitimate forms working

If a genuine enquiry is blocked, make a temporary exception for that form while keeping the same check elsewhere.

**How it works.** An exception names one site, one route, one rule, a reason, an approver and an expiry time. The rule stays active on every other route and site. The exception ends at its expiry time by itself. After adding one, send the genuine form again and send a test that should still be blocked elsewhere.

*Status: built, and tested against stand-in servers only.* [Protection guide](https://cyber-aus-wg.github.io/openwaf/protection/)

### Keep administration private

Give administrators a private way to manage OpenWAF while visitors use the public website.

**How it works.** A separate management service listens only on a private address, or behind an approved private tunnel. Authelia, a sign-in service, asks for a password and a security key or device authenticator. The portal shows installed components and guides and is read-only: publishing sites and changing policy are done with commands on the host. Time-limited access grants are planned and not yet enforced.

*Status: built, and tested on a developer machine only.* [Administration guide](https://cyber-aus-wg.github.io/openwaf/administration/)

### Recover after a bad change

Return to a known working configuration and check that customers can use the site again.

**How it works.** *Rolling back* activates the previous site definition and policy. *Restoring* rebuilds from a backup: configuration, policy, user accounts, application state and documents. You keep the backup passwords and signing keys away from the appliance. After either, send an ordinary request that should succeed, a harmless test that should be refused, then another ordinary request.

*Status: rollback and restore logic built; no restore onto a clean machine has been done.* [Recovery guide](https://cyber-aus-wg.github.io/openwaf/maintenance/recovery/)

## Where does OpenWAF fit?

A network interface is a connection to a network. These layouts are illustrative; none is a supported product configuration yet.

### Two interfaces

For a dedicated appliance with separate incoming and server networks.

[Two interfaces: how it is wired](https://cyber-aus-wg.github.io/openwaf/deployment/#two-interfaces)

### Three interfaces

For an organisation with a dedicated management network.

[Three interfaces: how it is wired](https://cyber-aus-wg.github.io/openwaf/deployment/#three-interfaces)

### One interface

For an existing host or virtual machine.

[One interface: how it is wired](https://cyber-aus-wg.github.io/openwaf/deployment/#one-interface)

## Help shape it

OpenWAF is at the stage where review is most useful. Read the design, try the parts that exist and tell us where the instructions are unclear.

[Explore deployment options](https://cyber-aus-wg.github.io/openwaf/deployment/) [About CyberAus](https://cyber-aus-wg.github.io/openwaf/about/#about-cyberaus)

[View the CyberAus LinkedIn group](https://www.linkedin.com/groups/40991368/)
