---
title: Administration portal for developers
---
A standalone Blazor WebAssembly client that reads `data/portal.json`.

```bash
dotnet test tests/administration/CyberAus.OpenWAF.Tests
dotnet publish src/CyberAus.OpenWAF.Web -c Release
python3 -m unittest discover -s tests/administration/us2
```
