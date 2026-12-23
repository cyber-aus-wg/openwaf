# Third-party notices

The [MIT licence](LICENSE) covers CyberAus-authored material only. This page
records what else is in the repository and what future releases must account
for. It is an engineering inventory, not legal advice.

## Included in this repository

### GitHub Spec Kit 1.2.2

Files under `.specify/scripts/`, `.specify/templates/`, `.specify/workflows/`,
`.specify/integrations/` and `.claude/skills/speckit-*/` come from
[GitHub Spec Kit](https://github.com/github/spec-kit), some with local changes.

```text
MIT License

Copyright GitHub, Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### Australian Signals Directorate publications

`specs/control-matrix.json`, `specs/acceptance.md` and the feature
specifications refer to and summarise the Essential Eight Maturity Model,
Essentials for Enterprise IT and the Information Security Manual, published by
the Australian Signals Directorate. © Commonwealth of Australia. ASD publishes
this material under
[Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)
unless it states otherwise. The summaries and identifiers beginning `E8-ML2-`
are this project's own and are not endorsed by ASD. The publications govern.

### Artwork

`artwork/logo.png` was generated with an OpenAI image model; the file carries a
C2PA content credential saying so. `logo-dark.png` is derived from it.
`cyber-aus-wg.png` and `.jpg` are the CyberAus Working Group badge, supplied by
the group; `cyber-aus-wg-badge.png` is derived from it. See
[name and logos](DISCLAIMER.md#name-and-logos).

## Selected components, not yet distributed

No third-party component is shipped today. Before any release, verify the
licence of each exact version, layer and extension and ship its notices.

| Component | Expected licence | Note |
| --- | --- | --- |
| NGINX OSS | BSD-2-Clause | |
| ModSecurity, ModSecurity-nginx, OWASP CRS and its image | Apache-2.0 | |
| Authelia | Apache-2.0 | |
| MudBlazor, .NET runtime | MIT | |
| Hugo | Apache-2.0 | Build time only |
| rsyslog | GPL-3.0 / LGPL-3.0 / Apache-2.0 by part | Source obligations if shipped |
| Prometheus | Apache-2.0 | |
| Grafana OSS | AGPL-3.0 | Verify distribution and source obligations separately |
| restic | BSD-2-Clause | |
| Debian base images and packages | Various, including GPL | Source obligations for shipped layers |

Tools downloaded by developers (`tools/install-dev-tools.sh`, the test VM image)
and Python packages installed for tests are not redistributed by this
repository. Windows Server, IIS and the Goat test application stay outside the
distributed appliance.

CyberAus and OpenWAF names and the images under `artwork/` are not MIT licensed; see [the notice](artwork/NOTICE.md).
