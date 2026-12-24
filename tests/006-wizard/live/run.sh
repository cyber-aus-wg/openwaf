#!/usr/bin/env bash
# Feature 006 against a disposable management stack: the shipped proxy, identity and setup API images with
# synthetic identities on loopback. The activation status is written here; nothing is applied.
# Needs the .NET 10 SDK, Docker with Compose, Hugo, curl, OpenSSL, jq and Playwright's Chromium.
# Arguments are passed to dotnet test.
set -euo pipefail
cd "$(dirname "$0")/../../.."
root=$PWD
host=portal.openwaf.test
# One name per run, so no run inherits another's identity database or containers.
project=openwaf-006-test-$$
folder=$(mktemp -d -t openwaf-006-XXXXXX)
site=$folder/site
volume=$project-state
compose=(docker compose -p "$project" -f deploy/management/compose.yaml -f deploy/setup/compose.yaml
         -f "$folder/override.yaml")

as_root() { # image, then chown arguments, on the activation folder
    docker run --rm --network none --user 0 --volume "$site/activation:/activation" --entrypoint chown "$@"
}

cleanup() {
    status=$?
    trap - EXIT
    if [[ -f $folder/override.yaml ]]; then
        (( status )) && "${compose[@]}" logs --no-color --tail 40 || true
        "${compose[@]}" down --volumes --remove-orphans >/dev/null 2>&1 || true
        docker volume rm -f "$volume" >/dev/null || true
        as_root "$OPENWAF_MANAGEMENT_IMAGE" -R "$(id -u):$(id -g)" /activation || true
    fi
    rm -rf "$folder"
    exit "$status"
}
trap cleanup EXIT

mkdir -p "$site"/{management/tls,identity/users,identity/secrets,portal,activation/{requests,candidates,results}}
cp deploy/management/nginx.conf.template "$site/management/"
cp deploy/identity/configuration.yml "$site/identity/"
printf "notifier:\n  filesystem:\n    filename: '/state/notification.txt'\n" > "$site/identity/notifier.yml"

# A synthetic authority and portal certificate, one day.
tls=$site/management/tls
openssl req -x509 -newkey rsa:2048 -nodes -days 1 -keyout "$folder/ca.key" -out "$folder/ca.crt" \
    -subj "/CN=Synthetic test CA" 2>/dev/null
printf 'subjectAltName=DNS:%s\nextendedKeyUsage=serverAuth\n' "$host" > "$folder/san.cnf"
openssl req -newkey rsa:2048 -nodes -keyout "$tls/portal.key" -out "$folder/portal.csr" -subj "/CN=$host" 2>/dev/null
openssl x509 -req -in "$folder/portal.csr" -CA "$folder/ca.crt" -CAkey "$folder/ca.key" -CAcreateserial \
    -days 1 -extfile "$folder/san.cnf" -out "$tls/portal.crt" 2>/dev/null
spki=$(openssl x509 -in "$tls/portal.crt" -pubkey -noout | openssl pkey -pubin -outform der |
    openssl dgst -sha256 -binary | base64)

for name in session_secret storage_key reset_secret smtp_password; do
    openssl rand -hex 48 > "$site/identity/secrets/$name"
done
password=$(openssl rand -hex 24)

built=$(tools/build-images.sh management identity)
eval "$built"
docker build --quiet -f deploy/setup/images/setup-api/Dockerfile -t openwaf/setup-api:local . >/dev/null
OPENWAF_SETUP_IMAGE=$(docker image inspect --format '{{index .RepoDigests 0}}' openwaf/setup-api:local)

hash=$(docker run --rm --network none --entrypoint authelia "$OPENWAF_IDENTITY_IMAGE" \
    crypto hash generate argon2 --password "$password")
hash=${hash##*Digest: }
user() { printf '  %s: {disabled: false, displayname: %s, password: "%s", email: %s@openwaf.test, groups: [%s]}\n' \
    "$1" "$1" "$hash" "$1" "$2"; }
{ echo "users:"; user admin-a openwaf-admins; user user-a staff; } > "$site/identity/users/users.yml"

# The portal as released, with the synthetic inventory and guides of feature 003.
fixtures=tests/administration/fixtures/valid
dotnet publish src/CyberAus.OpenWAF.Web -c Release -o "$folder/web" >/dev/null
cp -r docs/administration "$folder/docs"
cp -r "$fixtures/guides/." "$folder/docs/"
jq --slurpfile extension "$fixtures/extension-metadata.json" '.extension = $extension[0]' \
    portal/data/components.json > "$folder/components.json"
python3 portal/build.py publish "$fixtures/inventory-release-a.json" --metadata "$folder/components.json" \
    --docs "$folder/docs" --web "$folder/web/wwwroot" --allow-host extension.openwaf.test --out "$site/portal"

cat > "$site/activation/results/status.json" <<'JSON'
{"activeRevision": "none", "activeSite": null, "trustReferences": [], "policies": [],
 "origins": [{"address": "web01.example.com.au", "port": 443}]}
JSON
chmod -R u=rwX,go=rX "$site"
# As tmpfiles.d does on a host: the two written folders belong to the reserved setup API user.
as_root "$OPENWAF_MANAGEMENT_IMAGE" -R 8060:8060 /activation/requests /activation/candidates

docker volume create "$volume" >/dev/null
docker run --rm --network none --user 0 --volume "$volume:/state" --entrypoint chown \
    "$OPENWAF_MANAGEMENT_IMAGE" 8000:8000 /state
printf 'volumes:\n  identity-state:\n    name: %s\n    external: true\n' "$volume" > "$folder/override.yaml"

port=$(shuf -i 30000-39999 -n 1)
export OPENWAF_ROOT=$site OPENWAF_PORTAL_HOST=$host OPENWAF_PORTAL_URL=https://$host:$port
export OPENWAF_MANAGEMENT_ADDRESS=127.0.0.1 OPENWAF_MANAGEMENT_PORT=$port OPENWAF_SETUP_IMAGE
export OPENWAF_NTP_ADDRESS=udp://127.0.0.1:123 OPENWAF_SMTP_SENDER=openwaf@openwaf.test
export OPENWAF_SMTP_ADDRESS=submission://smtp.openwaf.test:587 OPENWAF_SMTP_USERNAME=openwaf
"${compose[@]}" up -d --wait --wait-timeout 180 identity
"${compose[@]}" up -d
curl --silent --fail --retry 90 --retry-delay 1 --retry-all-errors --noproxy '*' --cacert "$folder/ca.crt" \
    --resolve "$host:$port:127.0.0.1" "https://$host:$port/auth/api/health" >/dev/null

OPENWAF_E2E_URL=$OPENWAF_PORTAL_URL OPENWAF_E2E_SPKI=$spki OPENWAF_E2E_PASSWORD=$password \
OPENWAF_E2E_SITE=$site OPENWAF_E2E_PROJECT=$project OPENWAF_E2E_ROOT=$root \
    dotnet test tests/006-wizard/live "$@"
