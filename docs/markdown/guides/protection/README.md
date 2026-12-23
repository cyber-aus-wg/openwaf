# Web application protection

The gateway is the only public listener for a protected application. It is NGINX
with ModSecurity and the OWASP Core Rule Set 4.25.2, from a digest-pinned image.
Not validated for production use.

## Core Rule Set staging

The gateway reads the Core Rule Set from a read-only mount at
`/opt/openwaf/upstream`, filled from `OPENWAF_UPSTREAM_RULES` (default
`/srv/openwaf/upstream`). Stage it from the pinned image before the first
activation:

```sh
python3 deploy/gateway/upstream/stage.py /srv/openwaf/upstream
```

The command copies the release out of the image with `docker create` and
`docker cp` (no network) and writes `MANIFEST.json` with a SHA-256 for each file.
Activation refuses the release with `UPSTREAM_MISSING`, `UPSTREAM_VERSION` or
`UPSTREAM_CHANGED:<file>` when the folder is absent, of another release or altered
since staging. The gateway cannot write the folder: the mount is read-only, and the
test `tests/protection/us2/test_upstream.py` shows each write attempt refused. Rule
updates replace the whole folder under 008 and never edit it in place.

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

   Options: `--rate PER_SECOND:BURST`, `--exceptions exceptions.json`, and
   `--limits limits.json` (see Owner-approved limits below).
4. Validate and activate:

   ```sh
   python3 deploy/gateway/validation/activate.py --state /srv/openwaf/gateway \
     --site site.json --bundle bundle-p1 --secrets SECRETS --public-key sign.pub \
     --compose -p PROJECT -f compose.yaml
   ```

   Leave `--compose` off before the first start. The result is a
   `policy-validation` record; exit 0 accepted, 1 refused, 2 could not run. A
   refused candidate leaves the running release as it was.

## Owner-approved limits

The signed `settings.json` may carry `limits`, with `defaults` and `maximums`
for `bodyBytes`, `connectSeconds` and `readSeconds`. Each value is a positive
integer and no default may exceed its maximum. When `limits` is present, the
validator refuses a site whose value is above the maximum for that key
(`LIMIT_ABOVE_MAXIMUM`), and the signature covers the values, so a raised maximum
is refused as a signature failure. Without `limits` no maximum is enforced.
The values are the owner's decision. Nothing in the repository sets them, and a
bundle built from the shipped folders carries none.

Schema for `limits.json`: one object with exactly two keys, `defaults` and
`maximums`. Each holds exactly `bodyBytes`, `connectSeconds` and `readSeconds`,
each a positive integer (JSON integer, not a string or a fraction). The bundle
is refused as `LIMITS` when a key is missing, extra, null or not a positive
integer, or when a default is above its maximum. A refused bundle is not offered
at all, so the site has no limits until the bundle is corrected and signed again.

The tracked template is `policies/gateway/limits.template.json`. It has all six
values set to `null`, so it is refused until the owner fills it in:

```json
{
  "defaults": {"bodyBytes": null, "connectSeconds": null, "readSeconds": null},
  "maximums": {"bodyBytes": null, "connectSeconds": null, "readSeconds": null}
}
```

Copy it outside the repository, fill the six values from the owner's approval,
and pass the copy to `--limits`. Do not commit the filled copy. The test
`tests/protection/us2/test_limits_template.py` checks the template's shape and
that a bundle built from it is refused.

The values are not in this document. The numbers in the examples and tests are
synthetic.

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
