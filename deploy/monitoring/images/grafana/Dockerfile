# Grafana distroless slim leaves out the Prometheus data source. Its published
# plugin (13.3.2) is built with a vulnerable Go toolchain, so the backend is
# rebuilt from the same revision; the web files come from the published archive.
# The rebuilt plugin cannot carry Grafana's signature: grafana.ini allows that
# one unsigned ID, and the image digest is what protects it.
FROM golang:1.27.5-alpine@sha256:8a75a689dd0c842764e6df05ff6d8a06fd2c2824f3668352f747bef28e6b39fa AS build
ARG COMMIT=6448787d9fd564f5b8c7b257185d68b5a16bb846
ADD --checksum=sha256:e4a7abf4b3a6fc56bfae0dce56868941555b7107376ac516644d45df6aa5e60f \
    https://grafana.com/api/plugins/prometheus/versions/13.3.2/download?os=linux&arch=amd64 /tmp/plugin.zip
RUN apk upgrade --no-cache && apk add --no-cache git
WORKDIR /src
RUN git init -q . && git fetch -q --depth 1 https://github.com/grafana/grafana-prometheus-datasource "$COMMIT" \
 && git checkout -q FETCH_HEAD && test "$(git rev-parse HEAD)" = "$COMMIT"
ENV CGO_ENABLED=0 GOTOOLCHAIN=local
RUN go get golang.org/x/net@v0.64.0 \
 && mkdir /out && unzip -q /tmp/plugin.zip -d /out \
 && rm /out/prometheus/MANIFEST.txt /out/prometheus/gpx_* \
 && go build -trimpath -tags arrow_json_stdlib \
      -ldflags "-s -w -X main.pluginID=prometheus -X main.version=13.3.2" \
      -o /out/prometheus/gpx_grafana-prometheus-datasource_linux_amd64 ./pkg

FROM grafana/grafana:13.4.1-distroless-slim@sha256:abde81c094a37378d47156f47adf24136474622a7797bf5a18bf4aaf9d1b40c2
COPY --from=build /out/prometheus /usr/share/grafana/data/plugins-bundled/prometheus
