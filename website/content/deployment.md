# Deployment options

OpenWAF is in development. These layouts are **illustrative**, not supported configurations, and there is no installation release yet.

A *network interface* is a connection to a network, sometimes called a network interface card (NIC). It may be physical or virtual. The number of interfaces does not by itself keep anything separate: that depends on routing, firewall rules, which addresses services listen on, and whether anything else can reach your web servers.

## Two interfaces {#two-interfaces}

Suits a dedicated appliance with separate incoming and server networks.

{{figure:two}}

| Interface | Carries | Must block |
| --- | --- | --- |
| Incoming | Web requests from your perimeter firewall on port 443 | Administration, and direct traffic to the servers |
| Private | Permitted requests to the servers, and administration from approved devices | Administration from any other device |

## One interface {#one-interface}

Suits an existing host or virtual machine.

{{figure:one}}

| Interface | Carries | Must block |
| --- | --- | --- |
| Network connection | Web requests forwarded by your router, and permitted requests to the servers | Visitors reaching a server directly; limit each server to the proxy |
| Private tunnel | Administration from approved devices | The management portal on the network connection |

## Three interfaces {#three-interfaces}

Suits an organisation with a dedicated management network.

{{figure:three}}

| Interface | Carries | Must block |
| --- | --- | --- |
| Incoming | Web requests on port 443 | Administration and direct server access |
| Server | Permitted requests to the servers | New connections from the servers to administration |
| Management | The management portal, from approved devices | Public visitors |

A version of these firewall rules has been exercised on one test virtual machine using simulated client, management and server networks. That is not a test of your network.

## Where it runs {#where-it-runs}

Where OpenWAF runs is a separate choice from how it connects. Docker networks inside the host are not the same as the host's interfaces.

| Host | Host updates and firewall | Perimeter firewall | Backups |
| --- | --- | --- | --- |
| Managed Debian 13: the project supplies host configuration (planned as an installable profile) | Supplied by the project, operated by you | You | You keep them, using the project's tools |
| A host you manage | You, and you record the evidence | You | You |

You also provide the web servers, their certificates, a public certificate for each site name, a private way to administer and somewhere to send logs.

## Prerequisites and installation {#prerequisites}

No installation guide exists yet. The [protection guide](page:protection/) lists what publishing a site needs, and the [guides index](page:guides) shows what is still missing.

## How to check your setup {#check}

Use a client on the outside of your network for the public checks. A test run on the appliance itself cannot prove them.

1. From an outside client, send an ordinary request. It reaches the correct server once.
2. Send a harmless test request that your policy should block. It is refused, and the server's own log shows it never arrived.
3. Send another ordinary request. It succeeds.
4. From the outside client, try to reach the management portal. It must not answer.
5. From the outside client, and from any network that should not have access, try to reach the protected server directly. It must be refused.
