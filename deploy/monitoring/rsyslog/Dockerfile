# Built at release time; 005 records the resulting digest.
FROM debian:13-slim@sha256:faa19aad47c2bab02ff384beff2e98af8a452d6a089015a639b502e123d48979
RUN apt-get update \
 && apt-get install -y --no-install-recommends rsyslog rsyslog-relp \
 && rm -rf /var/lib/apt/lists/* \
 && mkdir -p /var/spool/openwaf /var/lib/openwaf-logs /var/log/openwaf/in /var/log/openwaf/identity-events \
 && chown 10514:10514 /var/spool/openwaf /var/lib/openwaf-logs
COPY start.sh /usr/local/bin/start.sh
COPY rsyslog.conf /etc/openwaf-rsyslog.conf
USER 10514:10514
ENTRYPOINT ["/bin/sh", "/usr/local/bin/start.sh"]
