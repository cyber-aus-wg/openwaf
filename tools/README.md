# Tools

`verify_repository.py` runs the offline repository checks. Inventory ([001](../specs/001-appliance/plan.md)), maintenance and recovery ([005](../specs/005-maintenance/plan.md)) utilities come later.

## Development tools

```bash
tools/install-dev-tools.sh            # install pinned tools into ~/.local/bin
tools/install-dev-tools.sh --check    # report only
```

Installs Hugo (extended), Goss, go-ftw, k6, Syft, Trivy and restic as pinned,
checksum-verified binaries for Linux x86_64, without sudo. It reports, but does
not install, the host tools: Git, Python 3, pytest, Docker with the Compose
plugin, the .NET SDK, curl, OpenSSL, dig, ss and jq. Playwright Chromium is
installed by the browser test project at its own pinned version.
