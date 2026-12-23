<!--hero-->
**Free and open source** · <span class="status">In development</span>

# Protect your websites, apps and APIs

OpenWAF is a web application firewall (WAF) you run on your own infrastructure. It sits in front of your web servers and checks incoming requests for signs of an attack.

**OpenWAF is in development and has no release.** It is not validated for production, so do not place it in front of a live application. Parts of it run in tests; the appliance you would install is planned.

[Explore deployment options](page:deployment){.button} [View on GitHub](https://github.com/cyber-aus-wg/openwaf){.button .secondary}
<!--hero-figure-->
{{figure:hero}}
<!--/hero-->

## How it works {#how-it-works}

A *reverse proxy* receives requests on behalf of a web server. In OpenWAF, the NGINX web server receives each request and passes it through ModSecurity, an inspection engine, using the OWASP Core Rule Set, a maintained collection of attack-detection rules. A permitted request goes on to the server you configured. A blocked one is refused and never reaches it.

This only protects you if visitors cannot reach your server some other way. Your firewall and network must allow the server to accept web requests from OpenWAF only. See [how to check your setup](page:deployment#check).

{{features}}

## Where does OpenWAF fit? {#where-it-fits}

A network interface is a connection to a network. These layouts are illustrative; none is a supported product configuration yet.

{{deployment-preview}}

## Help shape it {#next-step}

OpenWAF is at the stage where review is most useful. Read the design, try the parts that exist and tell us where the instructions are unclear.

[Explore deployment options](page:deployment){.button} [About CyberAus](page:about#about-cyberaus){.button .secondary}

[View the CyberAus LinkedIn group](https://www.linkedin.com/groups/40991368/)
