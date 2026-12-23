# Prometheus 3.17.0 rebuilt with a corrected Go toolchain and modules. The web
# interface assets are not built: Grafana is the only interface used.
FROM golang:1.27.5-alpine@sha256:8a75a689dd0c842764e6df05ff6d8a06fd2c2824f3668352f747bef28e6b39fa AS build
ARG COMMIT=09044a3c117f4690a75518ae0ef591a9c7181939
RUN apk upgrade --no-cache && apk add --no-cache git
WORKDIR /src
RUN git init -q . && git fetch -q --depth 1 https://github.com/prometheus/prometheus "$COMMIT" \
 && git checkout -q FETCH_HEAD && test "$(git rev-parse HEAD)" = "$COMMIT"
ENV CGO_ENABLED=0 GOTOOLCHAIN=local
# v0.317.0 is the module version of release 3.17.0. Committing and tagging the
# module change keeps the version embedded in the binaries accurate.
RUN go get golang.org/x/net@v0.64.0 \
 && git -c user.name=build -c user.email=build@invalid commit -qam "golang.org/x/net 0.64.0" \
 && git tag v0.317.0
RUN for name in prometheus promtool; do \
      go build -trimpath -tags netgo -o /out/$name \
        -ldflags "-s -w -X github.com/prometheus/common/version.Version=3.17.0 -X github.com/prometheus/common/version.Revision=$COMMIT -X github.com/prometheus/common/version.Branch=openwaf-rebuild" \
        ./cmd/$name || exit 1; \
    done

FROM prom/prometheus:v3.17.0-distroless@sha256:da69494562e9fa47571082e3f58f1441f39c5056095f374105ba71480a32245e
COPY --from=build /out/prometheus /out/promtool /bin/
USER 65532:65532
