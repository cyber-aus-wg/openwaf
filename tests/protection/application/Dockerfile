# Test-only. Chromium and its libraries come from the pinned Playwright image.
FROM mcr.microsoft.com/playwright/python:v1.66.1-noble@sha256:1d5f6a9023d01cfbde83df74ac04bd7993bdde2ca3533ae78d1d06db8a2bc9f2
# Apply the published fixes for the image's packages, and drop build tools that
# carry findings and are not needed at run time.
RUN apt-get update && apt-get upgrade -y --no-install-recommends && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --require-hashes --only-binary=:all: -r /tmp/requirements.txt \
    && pip uninstall -y setuptools wheel pip
USER pwuser
