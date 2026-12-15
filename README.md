# Othman Altamimi — personal website

Static bilingual site (English `index.html`, Arabic `ar.html`), hosted on GitHub Pages.

## Structure
- `index.html`, `ar.html` — the pages (generated, do not edit by hand)
- `assets/` — portrait, signature, logos, icons, share image
- `robots.txt`, `sitemap.xml`, `site.webmanifest`
- `_build/` — sources (ignored by GitHub Pages because the folder starts with `_`)
  - `build.py` — page template and all EN/AR copy
  - `styles.css`, `app.js` — design and interactions
  - `posts.js` — LinkedIn posts shown in Insights
  - `add_posts.py` — adds new LinkedIn posts
  - `og_image.py` — regenerates `assets/og-image.jpg`

## Update the site
```bash
python _build/build.py
```
Then commit and push; GitHub Pages republishes automatically.
