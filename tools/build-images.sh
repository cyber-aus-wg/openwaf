#!/usr/bin/env bash
# Build the images OpenWAF builds itself and print their references as
# environment assignments for the Compose fragments:
#
#   eval "$(tools/build-images.sh)"                all images
#   eval "$(tools/build-images.sh rsyslog ...)"    some of them
#
# Needs Docker with the containerd image store (local builds get a digest).
set -euo pipefail
cd "$(dirname "$0")/.."

(( $# )) || set -- management identity setup-api exporter prometheus grafana rsyslog
for name in "$@"; do
    context=""
    case "$name" in
        management) dir=deploy/management/images/nginx ;;
        identity)   dir=deploy/management/images/authelia ;;
        # Built from the repository root: it publishes the product sources.
        setup-api)  dir=deploy/setup/images/setup-api; context=. ;;
        exporter)   dir=deploy/monitoring/images/exporter ;;
        prometheus) dir=deploy/monitoring/images/prometheus ;;
        grafana)    dir=deploy/monitoring/images/grafana ;;
        rsyslog)    dir=deploy/monitoring/rsyslog ;;
        *)          echo "unknown image: $name" >&2; exit 2 ;;
    esac
    docker build --quiet --tag "openwaf/$name:local" --file "$dir/Dockerfile" "${context:-$dir}" >&2
    reference="$(docker image inspect --format '{{index .RepoDigests 0}}' "openwaf/$name:local")"
    variable=${name%-api}
    echo "export OPENWAF_${variable^^}_IMAGE=$reference"
done
