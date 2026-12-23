# Getting started: set up your tools

This takes about five minutes. You need Linux on x86_64 and an internet
connection. Nothing here needs `sudo` unless a basic tool is missing in step 1.

> **Who is this for?** OpenWAF **developers**. If you want to install OpenWAF
> to protect your own web server, this is not the page you need; that operator
> guide is not written yet.

## 1. Check what you already have

From the repository root:

```bash
tools/install-dev-tools.sh --check
```

You get one line per tool, marked `ok` or `MISSING`. Nothing is changed.

If anything under **Host tools** is missing, install it with your package
manager. On Debian or Ubuntu:

```bash
sudo apt install git python3 python3-pytest curl openssl bind9-dnsutils iproute2 jq dotnet-sdk-10.0
```

Docker and its Compose plugin come from Docker's own instructions:
[Install Docker Engine](https://docs.docker.com/engine/install/).

## 2. Install the project tools

```bash
tools/install-dev-tools.sh
```

This downloads eight tools into `~/.local/bin`, each at a fixed version and
checked against a known checksum before it is installed:

| Tool | What you use it for |
| --- | --- |
| Hugo | Building the offline guides |
| Goss | Checking services, listeners and permissions |
| go-ftw | Running the firewall rule regression tests |
| k6 | Load testing |
| Syft | Listing what is inside a release |
| Trivy | Scanning for known vulnerabilities |
| Gitleaks | Finding committed secrets, including in Git history |
| restic | Backup and restore |

It is safe to run again. Tools already at the right version are skipped.

## 3. Confirm it worked

```bash
tools/install-dev-tools.sh --check && python3 tools/verify_repository.py
```

You are ready when every tool says `ok` and the last line reads
`Repository checks: passed`.

## If something goes wrong

| What you see | What to do |
| --- | --- |
| `Add ... to PATH` | Add `export PATH="$HOME/.local/bin:$PATH"` to `~/.bashrc`, then open a new terminal. |
| `CHECKSUM MISMATCH` | The download did not match the expected file. Nothing was installed. Run the script again; if it repeats, stop and report it. |
| `the Docker daemon is not reachable` | Start Docker, or add yourself to the `docker` group and sign in again. |
| `This script pins Linux x86_64 builds only` | Other platforms are not set up yet. Use a Linux x86_64 machine or VM. |

## Optional: the test VM

Some tests need a throwaway Debian machine. One command sets it up:

```bash
tools/setup-vm.sh
```

See [the test VM](https://cyber-aus-wg.github.io/openwaf/test-vm.html) for what it is for.

## Next

Read [CONTRIBUTING](https://github.com/cyber-aus-wg/openwaf/blob/main/CONTRIBUTING.md) for how the work is divided, then the
package for your feature under [specs](https://github.com/cyber-aus-wg/openwaf/blob/main/specs/acceptance.md).
