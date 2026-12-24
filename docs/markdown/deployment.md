# Deployment options

OpenWAF is in development. These layouts are **illustrative**, not supported configurations, and there is no installation release yet.

A *network interface* is a connection to a network, sometimes called a network interface card (NIC). It may be physical or virtual. The number of interfaces does not by itself keep anything separate: that depends on routing, firewall rules, which addresses services listen on, and whether anything else can reach your web servers.

## Two interfaces

Suits a dedicated appliance with separate incoming and server networks.

**Diagram: Two interfaces.** Incoming requests and server traffic use separate networks.

- Internet, then the perimeter firewall, then the incoming interface of OpenWAF.
- OpenWAF's private interface connects to the application servers.
- An approved device administers OpenWAF from the private side.
- Blocked: administration from the Internet, and any path to the servers that avoids OpenWAF.

| Interface | Carries | Must block |
| --- | --- | --- |
| Incoming | Web requests from your perimeter firewall on port 443 | Administration, and direct traffic to the servers |
| Private | Permitted requests to the servers, and administration from approved devices | Administration from any other device |

## One interface

Suits an existing host or virtual machine.

**Diagram: One interface.** One network connection carries incoming requests and server traffic.

- Internet, then the router, which forwards web requests to OpenWAF.
- OpenWAF reaches the application servers over the same network connection.
- An approved device administers OpenWAF through a private tunnel.
- Blocked: visitors reaching a server directly; each server accepts web requests from the proxy only.

| Interface | Carries | Must block |
| --- | --- | --- |
| Network connection | Web requests forwarded by your router, and permitted requests to the servers | Visitors reaching a server directly; limit each server to the proxy |
| Private tunnel | Administration from approved devices | The management portal on the network connection |

## Three interfaces

Suits an organisation with a dedicated management network.

**Diagram: Three interfaces.** Incoming requests, server connections and administration are separate.

- Internet, then the perimeter firewall, then the incoming interface of OpenWAF.
- The server interface connects to the application servers.
- The management interface connects to the management network, where approved devices are.
- Blocked: the management portal from any network except the management network.

| Interface | Carries | Must block |
| --- | --- | --- |
| Incoming | Web requests on port 443 | Administration and direct server access |
| Server | Permitted requests to the servers | New connections from the servers to administration |
| Management | The management portal, from approved devices | Public visitors |

A version of these firewall rules has been exercised on one test virtual machine using simulated client, management and server networks. That is not a test of your network.

## Where it runs

Where OpenWAF runs is a separate choice from how it connects. Docker networks inside the host are not the same as the host's interfaces.

| Host | Host updates and firewall | Perimeter firewall | Backups |
| --- | --- | --- | --- |
| Managed Debian 13: the project supplies host configuration (planned as an installable profile) | Supplied by the project, operated by you | You | You keep them, using the project's tools |
| A host you manage | You, and you record the evidence | You | You |

You also provide the web servers, their certificates, a public certificate for each site name, a private way to administer and somewhere to send logs.

## Prerequisites and installation

No installation guide exists yet. An installable Core appliance is the next milestone (see the [MVP scope](https://github.com/cyber-aus-wg/openwaf/blob/main/design/mvp-scope.md)). The [protection guide](https://cyber-aus-wg.github.io/openwaf/protection/) lists what publishing a site needs, and the [guides index](https://cyber-aus-wg.github.io/openwaf/guides/) shows what is still missing.

## How to check your setup

Use a client on the outside of your network for the public checks. A test run on the appliance itself cannot prove them.

1. From an outside client, send an ordinary request. It reaches the correct server once.
2. Send a harmless test request that your policy should block. It is refused, and the server's own log shows it never arrived.
3. Send another ordinary request. It succeeds.
4. From the outside client, try to reach the management portal. It must not answer.
5. From the outside client, and from any network that should not have access, try to reach the protected server directly. It must be refused.
