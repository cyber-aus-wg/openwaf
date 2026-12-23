# Public website

<https://cyber-aus-wg.github.io/openwaf/>. GitHub Pages serves `docs/` on `main`
as it stands (`docs/.nojekyll` turns Jekyll off), so what you build and test is
what is published. **Every file under `docs/` is public**, linked or not.

```bash
website/build.py            # regenerate docs/ (needs the pinned Hugo)
website/build.py --serve    # preview at http://127.0.0.1:8000/openwaf/
python3 -m unittest discover -s tests/administration/website
node website/check_layout.mjs [screenshot-folder]   # Node 22+ and Chrome
```

| Change | Edit |
| --- | --- |
| Homepage, features, deployment, About, guide index | `website/content/*.md` |
| A guide | its Markdown under `docs/`, then build |
| Publish a new guide | add it to `GUIDES` in `website/build.py` |
| Diagrams and their text equivalents | `website/diagrams.py` |
| Header, footer, metadata | `website/layouts/_default/single.html` |
| Logos and icons | replace the originals in `artwork/`, run `website/brand.py`, then build |

Build output is listed in `website/generated.txt`. Do not edit those files by
hand: the test fails when `docs/` differs from a fresh build.
