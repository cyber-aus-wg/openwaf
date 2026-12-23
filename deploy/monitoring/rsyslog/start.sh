#!/bin/sh
# Refuse to start on a missing site value. There are no delivery defaults.
set -eu
for name in COLLECTOR_HOST COLLECTOR_PORT COLLECTOR_NAME QUEUE_MESSAGES QUEUE_BYTES; do
    eval "value=\${$name:-}"
    [ -n "$value" ] || { echo "openwaf-rsyslog: $name is not set" >&2; exit 2; }
done
for file in ca.crt client.crt client.key; do
    [ -r "/etc/openwaf/tls/$file" ] || { echo "openwaf-rsyslog: /etc/openwaf/tls/$file is not readable" >&2; exit 2; }
done
umask 027
rsyslogd -N1 -f /etc/openwaf-rsyslog.conf
exec rsyslogd -n -iNONE -f /etc/openwaf-rsyslog.conf
