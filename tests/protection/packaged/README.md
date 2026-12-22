# Packaged gateway check (Wave 0)

```bash
python3 -m unittest discover -s tests/protection/packaged -v
```

Needs Docker with the Compose plugin, OpenSSL and, on first run, network access
to pull two digest-pinned images. It creates the disposable Compose project
`openwaf-002-test` with synthetic certificates and publishes one loopback port.
Missing tools are errors, not skips.

It shows that the selected image can allow, deny, record, verify its origin and
refuse a broken rule file. It is not the OpenWAF gateway: there is no site
renderer, approved policy or host restriction here, and the marker rule is
synthetic. It covers linux/amd64 only.

## What 002 must override

| Image default or behaviour | Consequence |
| --- | --- |
| `PROXY_SSL_VERIFY=off` | The origin's identity is not checked |
| The server block is `default_server` | Unknown hostnames are proxied to the origin |
| `client_max_body_size 0` in the proxy location | No proxy-side body limit |
| `nginx -t` accepts an unknown rule operator | Syntax testing cannot prove a rule still blocks |
| Audit records include headers and bodies by default | 004 must project an allow-list |
