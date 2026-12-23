# syntax=docker/dockerfile:1
# OpenWAF Alpine Gateway - Feature 009 T016
# Based on upstream ModSecurity CRS Alpine image with qualified runtime

FROM ghcr.io/coreruleset/modsecurity-crs:4.25-nginx-alpine-lts@sha256:a382a12313fd81319d83d15450288828a21ef62bfd5247d44a9f9d622a7f1c44

LABEL org.opencontainers.image.title="OpenWAF Alpine Gateway" \
      org.opencontainers.image.description="NGINX + ModSecurity + CRS gateway on Alpine Linux (musl)" \
      org.opencontainers.image.vendor="CyberAus OpenWAF" \
      org.opencontainers.image.version="4.25-nginx-alpine-lts"

# Runtime observation:
# - Base OS: Alpine Linux v3.24.4 (musl libc)
# - NGINX: 1.30.9
# - ModSecurity: libmodsecurity 3.0.19, ngx_http_modsecurity_module v1.0.5
# - CRS: 4.25.3
# - Module identity: sha256:670ebc89d2ab59b0295afc22cff935b16507d51c3b14f5196d04e07c23d290ee

# The upstream image provides:
# - Template-based configuration in /etc/nginx/templates/
# - Entrypoint scripts that render templates with envsubst at startup
# - CRS 4.25.3 installed at /etc/modsecurity.d/owasp-crs/
# - ModSecurity module at /usr/lib/nginx/modules/ngx_http_modsecurity_module.so

# Expose HTTP and HTTPS ports
EXPOSE 80 443

# Health check using the upstream image's built-in health endpoint
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://localhost/health || exit 1

# Use the upstream image's entrypoint and default command
# The entrypoint handles template rendering, CRS configuration, and nginx startup
ENTRYPOINT ["/docker-entrypoint.sh"]
CMD ["nginx", "-g", "daemon off;"]