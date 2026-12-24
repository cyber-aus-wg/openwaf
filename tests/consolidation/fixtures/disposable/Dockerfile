# Disposable control image: synthetic payload, test-only numeric identity, no secrets.
FROM scratch
ARG PAYLOAD=payload.json
COPY ${PAYLOAD} /etc/openwaf-test/payload.json
LABEL org.openwaf.test.role="synthetic-payload"
USER 65532:65532
