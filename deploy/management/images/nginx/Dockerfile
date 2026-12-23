# Upstream nginx plus the Alpine packages that have corrected versions.
# Versions are exact: the build fails, rather than drifts, when Alpine moves on.
FROM nginxinc/nginx-unprivileged:1.31.7-alpine@sha256:b5047b9b76845eac124358373c6852377c52e4b05834a47647e955dd91cb8f1e
USER root
RUN apk add --no-cache --upgrade \
    apk-tools=3.0.14-r0 libapk=3.0.14-r0 alpine-release=3.24.4-r0 \
    brotli-libs=1.2.1-r0 busybox=1.37.0-r35 busybox-binsh=1.37.0-r35 ssl_client=1.37.0-r35 \
    c-ares=1.34.9-r0 ca-certificates=20261020-r0 ca-certificates-bundle=20261020-r0 \
    curl=8.23.0-r0 libcurl=8.23.0-r0 libcrypto3=3.5.10-r0 libssl3=3.5.10-r0 \
    libexpat=2.11.0-r0 libxml2=2.13.9-r5 libxslt=1.1.43-r4 musl=1.2.6-r3 musl-utils=1.2.6-r3 \
    tzdata=2026f-r0 xz-libs=5.8.5-r0 zlib=1.4-r0 zstd-libs=1.6.0-r1
USER 101:101
