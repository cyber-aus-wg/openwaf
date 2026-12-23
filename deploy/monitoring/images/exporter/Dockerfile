# The exporter needs only the standard library. Removing pip also removes the
# setuptools copy it carries.
FROM python:3.14-slim@sha256:f184ac0582d6fbb935f7398493e0e2dc0a378afb0ee0ce9fe9cf42529e419f76
RUN python3 -m pip uninstall --yes --root-user-action=ignore pip \
 && rm -rf /usr/local/lib/python3.14/ensurepip \
 && install -d -o 8000 -g 101 /var/lib/openwaf-adapter
USER 10514:10514
