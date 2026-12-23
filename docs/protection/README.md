# Web application protection

The gateway is the only public listener for a protected application. It is NGINX
with ModSecurity and the OWASP Core Rule Set 4.25.2, from a digest-pinned image.
Not validated for production use.

## Publish or change a site

1. Put certificates under a secrets folder: `tls/NAME.crt` and `tls/NAME.key` for
   the public name, `trust/NAME.crt` for the authority that signed the origin.
2. Write the site file (`schemas/site.schema.json`). `expectedActiveRevision` is
   the revision you are replacing, or `none` the first time.
3. Build and sign the policy, on the machine that holds the signing key:

   ```sh
   openssl genpkey -algorithm ed25519 -out sign.key
   openssl pkey -in sign.key -pubout -out sign.pub
   python3 deploy/gateway/validation/bundle.py build bundle-p1 \
     --source policies/gateway/baseline --policy policy-a --revision p1 \
     --key sign.key --approver "name of approver"
   ```

   Options: `--rate PER_SECOND:BURST`, `--exceptions exceptions.json`.
4. Validate and activate:

   ```sh
   python3 deploy/gateway/validation/activate.py --state /srv/openwaf/gateway \
     --site site.json --bundle bundle-p1 --secrets SECRETS --public-key sign.pub \
     --compose -p PROJECT -f compose.yaml
   ```

   Leave `--compose` off before the first start. The result is a
   `policy-validation` record; exit 0 accepted, 1 refused, 2 could not run. A
   refused candidate leaves the running release as it was.

The validator checks the signature, rule digests, certificates, syntax and then
behaviour: every probe in the bundle is sent through a network-isolated copy of
the candidate. Syntax checking alone is not enough, because NGINX accepts some
misspelt rules.

## Before you protect an application

The defaults refuse things many applications use:

- methods other than GET, HEAD, POST and OPTIONS (rule 911100);
- request content types outside the rule set list, for example
  `application/octet-stream` (rule 920420);
- request bodies over `limits.bodyBytes`.

To permit more methods, add a local rule folder with `rules/*.conf` and
`probes.json` as another `--source`:

```text
SecAction "id:900200,phase:1,pass,t:none,nolog,setvar:'tx.allowed_methods=GET HEAD POST OPTIONS PUT DELETE'"
```

Not supported: WebSocket upgrades, HTTP/2 or HTTP/3 to clients, response body
inspection, plain HTTP listeners or origins.

## Exceptions

Each names a site, route, rule, reason, approver and expiry. A route ending `/`
is a prefix, otherwise it is exact. The rule tests the clock on each request, so
the exception ends on time with no reload. An expired exception must be removed
and the bundle signed again before the next activation is accepted.

## Changing the policy

1. Note the running revision from `/ready`.
2. Build and sign the new bundle with a new `--revision`, then activate it with
   `expectedActiveRevision` set to the running one and `--actor` naming who asked.
3. On `accepted`, confirm `/ready` reports the new revision and policy digest.
4. On `rejected`, nothing changed. The `reasons` say why: `STALE_REVISION` means
   another change activated first, so reread and reapply the edit; `PROBE` means a
   decision differs from the bundle's expectation; `RELOAD` means the running
   gateway kept the previous release.

Each decided attempt adds one record to `observations.jsonl` in the state folder
(actor, result, reason, active revision), and each release lists its image and
rule bundle identities in `identity.json`.

XML attribute values are inspected. This is an opt-in in CRS 4.25 LTS that the
baseline policy turns on; an application that carries markup or query-like text
in attributes may need a scoped exception.

## Operating

- Readiness: the container healthcheck, or `/ready` on 127.0.0.1:8081 inside it,
  reports revision, mode and policy digests.
- `dispatch` log lines give request ID, site, client, status, upstream address,
  revision, policy and mode. An empty upstream means nothing was sent, or that
  the origin name did not resolve (status 502).
- A block is status 403 with a rule ID in the `transaction` audit record for the
  same request ID, in `/var/log/openwaf/audit.log` inside the gateway. An origin failure is 502 or 504 with no rule.
- Audit and error logs can carry matched request data. Keep them restricted and
  export only allow-listed fields.
- The state folder holds private keys, readable by `OPENWAF_GID`. Old releases
  are not pruned.
- Certificate expiry is checked at activation only; monitor it separately.
- Roll back by activating the previous site file and bundle, with
  `expectedActiveRevision` set to the current revision.

Upstream projects: <https://nginx.org/>, <https://modsecurity.org/>,
<https://coreruleset.org/>.
