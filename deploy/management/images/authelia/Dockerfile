# Authelia 4.39.28 rebuilt with a corrected Go toolchain and corrected Go and
# browser modules, on a current Alpine base. The interactive API explorer
# (Swagger UI) is left out.
FROM golang:1.27.5-alpine@sha256:8a75a689dd0c842764e6df05ff6d8a06fd2c2824f3668352f747bef28e6b39fa AS source
ARG COMMIT=8da42b2348b0351c6284a2940a9c5eec3d4cd3fd
RUN apk upgrade --no-cache && apk add --no-cache git
WORKDIR /src
RUN git init -q . && git fetch -q --depth 1 https://github.com/authelia/authelia "$COMMIT" \
 && git checkout -q FETCH_HEAD && test "$(git rev-parse HEAD)" = "$COMMIT"

# web/ replaces the upstream package files: only what the bundle needs, with
# corrected versions and a committed lock file. Linting and coverage plugins go.
FROM node:lts-alpine@sha256:5f34ae846dc28d3666d2929d94301a3cf79ca946c36f467525ee869dfb171e33 AS web
COPY --from=source /src /src
# npm is only needed to install pnpm; its bundled modules are removed.
RUN apk upgrade --no-cache && npm install --global pnpm@12.30.1 \
 && rm -rf /usr/local/lib/node_modules/npm /usr/local/bin/npm /usr/local/bin/npx
COPY web/package.json web/pnpm-lock.yaml web/pnpm-workspace.yaml /src/web/
WORKDIR /src/web
RUN sed -i -e '/^import checkerPlugin/d' -e '/^import istanbul/d' \
      -e '/const istanbulPlugin = /,/: undefined;/d' -e '/checkerPlugin({/,/}),/d' \
      -e '/^ *istanbulPlugin,$/d' vite.config.ts \
 && pnpm install --frozen-lockfile --ignore-scripts \
 && pnpm exec vite build \
 && cp -r ../api ../internal/server/public_html/

FROM golang:1.27.5-alpine@sha256:8a75a689dd0c842764e6df05ff6d8a06fd2c2824f3668352f747bef28e6b39fa AS build
RUN apk upgrade --no-cache && apk add --no-cache gcc musl-dev
COPY --from=source /src /src
COPY --from=web /src/internal/server/public_html /src/internal/server/public_html
WORKDIR /src
ENV GOTOOLCHAIN=local CGO_ENABLED=1 CGO_CPPFLAGS="-D_FORTIFY_SOURCE=2 -fstack-protector-strong" CGO_LDFLAGS="-Wl,-z,relro,-z,now"
# Upstream holds x/net at 0.59.0 with a replace directive; drop it.
RUN go mod edit -dropreplace=golang.org/x/net \
 && go get golang.org/x/net@v0.64.0 golang.org/x/crypto@v0.60.0 github.com/klauspost/compress@v1.20.2
ARG VERSION=github.com/authelia/authelia/v4/internal/utils
RUN go build -buildmode=pie -trimpath -o /out/authelia \
    -ldflags "-linkmode=external -s -w -X $VERSION.BuildTag=v4.39.28 -X $VERSION.BuildCommit=8da42b2348b0351c6284a2940a9c5eec3d4cd3fd -X $VERSION.BuildBranch=openwaf-rebuild" \
    ./cmd/authelia/

FROM alpine:3.25@sha256:deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e
RUN apk upgrade --no-cache && apk add --no-cache ca-certificates tzdata
COPY --from=build /out/authelia /src/LICENSE /app/
ENV PATH="/app:$PATH" X_AUTHELIA_CONFIG=/config/configuration.yml
WORKDIR /app
USER 8000:8000
ENTRYPOINT ["authelia"]
