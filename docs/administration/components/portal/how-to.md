---
title: Publish the portal
---
Prerequisites: an inventory from a clean reconciliation, Hugo and the built
client.

1. `portal/build.py publish inventory.json --web <wwwroot> --out <directory>`
2. Expect `published`. Open the portal and check the generation time.
3. If it says `rejected`, read the reasons. The previous content stays live.
4. To undo, publish the previous release's inventory again.
