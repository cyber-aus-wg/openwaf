---
title: Management proxy for developers
---
An unprivileged NGINX with no gateway modules and no route to protected
applications. Configuration is in `deploy/management/`.
Run `python3 -m unittest discover -s tests/administration/access`.
