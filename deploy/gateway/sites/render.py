"""Render one complete, self-contained NGINX and ModSecurity release.

Nothing outside the release directory is site specific, so switching the
`current` link switches hostname, origin identity, TLS and policy together.
"""
import calendar
import ipaddress
import json
import re
import time

NAME = re.compile(r"(?=.{1,253}$)[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)*")
ROUTE = re.compile(r"/[A-Za-z0-9._~/-]*")
MOUNT = "/etc/openwaf"
UPSTREAM = "/opt/openwaf/upstream"   # read-only mount of the staged Core Rule Set (deploy/gateway/upstream)
LOGS = "/var/log/openwaf"


def unsafe_values(document, policies):
    """Refuse anything that could change the meaning of a rendered directive."""
    for site in document["sites"]:
        for label, value in (("hostname", site["hostname"]), ("expectedName", site["origin"]["expectedName"])):
            if not NAME.fullmatch(value):
                yield f"UNSAFE_VALUE:{site['id']} {label}"
        address = site["origin"]["address"]
        try:
            ipaddress.ip_address(address)
        except ValueError:
            if not NAME.fullmatch(address):
                yield f"UNSAFE_VALUE:{site['id']} address"
        for proxy in site["trustedProxies"]:
            try:
                network = ipaddress.ip_network(proxy)
            except ValueError:
                yield f"UNSAFE_VALUE:{site['id']} trustedProxies"
                continue
            if network.prefixlen < (8 if network.version == 4 else 32):
                yield f"UNSAFE_VALUE:{site['id']} trustedProxies too broad"
    for loaded in policies.values():
        for exception in loaded["policy"]["exceptions"]:
            if not ROUTE.fullmatch(exception["route"]):
                yield "UNSAFE_VALUE:exception route"
            if exception["site"] not in {s["id"] for s in document["sites"]}:
                yield f"EXCEPTION_SCOPE:{exception['site']}"


def exception_rules(exceptions):
    """Each exception tests the clock itself, so it lapses without a reload."""
    for index, item in enumerate(exceptions):
        until = calendar.timegm(time.strptime(item["expiresAt"], "%Y-%m-%dT%H:%M:%SZ"))
        match = "@beginsWith" if item["route"].endswith("/") else "@streq"
        yield (f'SecRule TIME_EPOCH "@lt {until}" "id:{9900000 + index},phase:1,pass,nolog,chain"\n'
               f'    SecRule REQUEST_FILENAME "{match} {item["route"]}" '
               f'"ctl:ruleRemoveById={item["ruleId"]}"\n')


def engine(site, loaded, base, probe=False):
    policy, body = loaded["policy"], site["limits"]["bodyBytes"]
    # Probes are read from the container's output; a live release writes the file.
    audit = "/dev/stdout" if probe else f"{LOGS}/audit.log"
    mode = {"enforce": "On", "detect": "DetectionOnly"}[policy["mode"]]
    settings = f"""SecRuleEngine {mode}
SecRequestBodyAccess On
SecRequestBodyLimit {body}
SecRequestBodyNoFilesLimit {body}
SecRequestBodyLimitAction Reject
SecRequestBodyJsonDepthLimit 512
SecArgumentsLimit 1000
SecPcreMatchLimit 100000
SecPcreMatchLimitRecursion 100000
SecResponseBodyAccess Off
SecTmpDir /tmp
SecDataDir /tmp
SecUploadDir /tmp
SecUploadKeepFiles Off
SecAuditEngine RelevantOnly
SecAuditLogRelevantStatus "^(?:5|4(?!04))"
SecAuditLogParts AHZ
SecAuditLogType Serial
SecAuditLogFormat JSON
SecAuditLog {audit}
SecArgumentSeparator &
SecCookieFormat 0
SecUnicodeMapFile /etc/modsecurity.d/unicode.mapping 20127
SecStatusEngine Off
SecRule REQUEST_HEADERS:Content-Type "^(?:application(?:/soap\\+|/)|text/)xml" \\
    "id:200000,phase:1,t:none,t:lowercase,pass,nolog,ctl:requestBodyProcessor=XML"
SecRule REQUEST_HEADERS:Content-Type "^application/(?:[a-z0-9.-]+\\+)?json" \\
    "id:200001,phase:1,t:none,t:lowercase,pass,nolog,ctl:requestBodyProcessor=JSON"
SecRule &ARGS "@ge 1000" "id:200007,phase:2,t:none,log,deny,status:400,msg:'Too many arguments'"
SecRule REQBODY_ERROR "!@eq 0" "id:200002,phase:2,t:none,log,deny,status:400,msg:'Request body not parsed'"
SecRule MULTIPART_STRICT_ERROR "!@eq 0" "id:200003,phase:2,t:none,log,deny,status:400,msg:'Multipart rejected'"
SecRule MULTIPART_UNMATCHED_BOUNDARY "@eq 1" "id:200004,phase:2,t:none,log,deny,msg:'Unmatched boundary'"
SecRule TX:/^MSC_/ "!@streq 0" "id:200005,phase:2,t:none,log,deny,msg:'ModSecurity internal error'"
Include {UPSTREAM}/crs-setup.conf
"""
    own = [e for e in policy["exceptions"] if e["site"] == site["id"]]
    local = "".join(f"Include {base}/policies/{policy['policy']}/{name}\n" for name in sorted(loaded["files"]))
    return settings + "".join(exception_rules(own)) + local + f"Include {UPSTREAM}/rules/*.conf\n"


def server(site, loaded, base, probe):
    sid, origin, limits = site["id"], site["origin"], site["limits"]
    host, address = site["hostname"], origin["address"]
    target = f"[{address}]" if ":" in address else address
    upstream = "http://127.0.0.1:8090" if probe else f"https://{target}:{origin['port']}"
    real = "".join(f"    set_real_ip_from {p};\n" for p in site["trustedProxies"])
    if real:
        real += "    real_ip_header X-Forwarded-For;\n    real_ip_recursive on;\n"
    limit = ""
    if loaded["rate"] and not probe:
        limit = f"    limit_req zone=rate_{sid.replace('.', '_').replace('-', '_')} burst={loaded['rate']['burst']} nodelay;\n"
    # An origin may name itself in a redirect or cookie, in any of these forms.
    private = dict.fromkeys((origin["expectedName"], target))
    redirects = "".join(f'        proxy_redirect {scheme}//{name}{port}/ https://$host/;\n'
                        for name in private
                        for port in (f":{origin['port']}", "")
                        for scheme in ("https:", "http:", ""))
    redirects += "".join(f'        proxy_cookie_domain {name} $host;\n' for name in private)
    return f"""server {{
    listen 8443 ssl;
    listen [::]:8443 ssl;
    server_name {host};
    ssl_certificate {base}/tls/{sid}.crt;
    ssl_certificate_key {base}/tls/{sid}.key;
    set $openwaf_site {sid};
    set $openwaf_policy {loaded["policy"]["digest"]};
    set $openwaf_mode {loaded["policy"]["mode"]};
{real}    if ($ssl_server_name != $host) {{ return 421; }}
{limit}    client_max_body_size {limits["bodyBytes"]};
    modsecurity on;
    modsecurity_rules_file {base}/{sid}.modsec.conf;
    modsecurity_transaction_id $request_id;
    add_header X-Request-Id $request_id always;
    location / {{
        set $openwaf_upstream {upstream};
        proxy_pass $openwaf_upstream;
        proxy_http_version 1.1;
        proxy_next_upstream off;
        proxy_connect_timeout {limits["connectSeconds"]}s;
        proxy_read_timeout {limits["readSeconds"]}s;
        proxy_send_timeout {limits["readSeconds"]}s;
        proxy_ssl_protocols TLSv1.2 TLSv1.3;
        proxy_ssl_verify on;
        proxy_ssl_verify_depth 3;
        proxy_ssl_trusted_certificate {base}/trust/{sid}.crt;
        proxy_ssl_server_name on;
        proxy_ssl_name {origin["expectedName"]};
        proxy_set_header Host $host;
        proxy_set_header Connection "";
        proxy_set_header X-Request-Id $request_id;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Host $host;
        proxy_set_header X-Forwarded-Proto https;
        proxy_set_header X-Forwarded-Port 443;
        proxy_set_header Forwarded "";
        proxy_set_header X-Original-URL "";
        proxy_set_header X-Rewrite-URL "";
        proxy_hide_header X-Request-Id;
        proxy_hide_header X-Powered-By;
        proxy_hide_header X-AspNet-Version;
{redirects}    }}
}}
"""


def nginx(document, policies, release, resolver, probe=False):
    base = f"{MOUNT}/releases/{release}"
    digests = sorted({p["policy"]["digest"] for p in policies.values()})
    mode = "detect" if any(p["policy"]["mode"] == "detect" for p in policies.values()) else "enforce"
    ready = json.dumps({"revision": document["revision"], "release": release, "mode": mode, "policies": digests},
                       separators=(",", ":"))
    zones = "".join(
        f"  limit_req_zone $binary_remote_addr zone=rate_{s['id'].replace('.', '_').replace('-', '_')}:1m "
        f"rate={policies[s['policyRef']]['rate']['perSecond']}r/s;\n"
        for s in document["sites"] if policies[s["policyRef"]]["rate"] and not probe)
    servers = "".join(server(s, policies[s["policyRef"]], base, probe) for s in document["sites"])
    stub = "  server { listen 127.0.0.1:8090; location / { return 200 'stub'; } }\n" if probe else ""
    kept = "" if probe else f"  access_log {LOGS}/dispatch.log dispatch;\n"
    log = ('\'{"event":"dispatch","time":"$time_iso8601","request_id":"$request_id","site":"$openwaf_site","client":"$remote_addr",\'\n'
           '    \'"method":"$request_method","status":$status,"upstream":"$upstream_addr",\'\n'
           f'    \'"revision":"{document["revision"]}","policy":"$openwaf_policy","mode":"$openwaf_mode"}}\'')
    return f"""load_module modules/ngx_http_modsecurity_module.so;
worker_processes auto;
pid /tmp/nginx.pid;
error_log /dev/stderr warn;
events {{ worker_connections 1024; }}
http {{
  include /etc/nginx/mime.types;
  default_type application/octet-stream;
  server_tokens off;
  resolver {resolver} valid=30s;
  client_body_temp_path /tmp/body;
  proxy_temp_path /tmp/proxy;
  fastcgi_temp_path /tmp/fastcgi;
  uwsgi_temp_path /tmp/uwsgi;
  scgi_temp_path /tmp/scgi;
  client_body_timeout 30s;
  limit_req_status 429;
  log_format dispatch escape=json {log};
  access_log /dev/stdout dispatch;
{kept}{zones}  map "" $openwaf_none {{ default ""; }}
  server {{
    listen 8443 ssl default_server;
    listen [::]:8443 ssl default_server;
    server_name _;
    ssl_reject_handshake on;
    set $openwaf_site "";
    set $openwaf_policy "";
    set $openwaf_mode "";
    return 421;
  }}
  server {{
    listen 127.0.0.1:8081;
    access_log off;
    location = /ready {{ default_type application/json; return 200 '{ready}'; }}
  }}
{servers}{stub}}}
"""
