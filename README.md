# glazekit-web

Website for **GlazeKit**, the glass home-screen widget studio for Android
([Google Play](https://play.google.com/store/apps/details?id=com.glazekit.app)).
Static site on GitHub Pages: plain HTML/CSS/JS, no framework, no trackers, no third-party requests.
Live at https://chiragyo.github.io/glazekit-web/

| Page | Path | Source |
|---|---|---|
| Landing | `/` | `content/home.html` |
| Widget catalogue (114) | `/widgets/` | `content/widgets.json` |
| Guides hub + 5 topic pages | `/blog/`, `/blog/topics/<topic>/` | `tools/build.py` (`CLUSTERS`) |
| 25 guides | `/blog/<slug>/` | `content/articles/<slug>.html` |
| Privacy Policy (Play Console URL) | `/privacy/` | hand-written, edit directly |
| Terms & Conditions | `/terms/` | hand-written, edit directly |
| 404, `sitemap.xml`, `robots.txt`, `blog/feed.xml`, `llms.txt` | | generated |

## Build
Generated HTML is committed, so GitHub Pages serves it as is. After changing anything in `content/`,
`tools/build.py` or the catalogue, rebuild and commit the output:

```bash
python3 tools/build.py          # standard library only; fails on broken links, unknown renders, bad meta lengths
python3 -m http.server 8787     # run from the parent folder, then open http://localhost:8787/glazekit-web/
```

Images come from the Android repo's real assets (StoreArtExporter widget renders, app captures, Play graphics).
Rebuild them only when renders change (needs Pillow; takes a few minutes):

```bash
python3 tools/images.py ../widget-app-android
```

## Writing a guide
Create `content/articles/<slug>.html`: a `<!--meta {...} -->` JSON header (order, title ≤ 60 chars, description
70–165 chars, unique primary `keyword`, `cluster`, `date`, `hero` render, `lead`, `answer`, `faqs`, `related`, `cta`)
followed by the body. Shortcodes: `[[w:k_word_clock|caption]]`, `[[ws:a,b|caption]]`, `[[app:03-discover|caption]]`,
`[[a:slug|text]]`, `[[widget:id|text]]`, `[[cta]]`. See the docstring in `tools/build.py`. Facts about the app must match
the app's code; never add ratings, reviews or numbers the Play listing doesn't show. Strategy and keyword map:
`SEO-STRATEGY.md`.

## Files
- `assets/site.css`, `assets/site.js` — the one stylesheet and script for every page
- `assets/fonts/` — Bebas Neue and Outfit 300/500 from the app (SIL OFL, licences beside them)
- `assets/img/w/` — widget renders (WebP, 2× density) and `sizes.json`; `assets/img/app/` app captures;
  `assets/img/play/` Play screenshots; `assets/og-image.jpg` share image (1200×630)

## Rules
No backdrop blur, no video, no extra web fonts, images lazy-loaded with width/height (hero excepted), motion on
transform/opacity only, `prefers-reduced-motion` respected, no cookies or analytics (the Privacy Policy says so).
Google Play links carry a `referrer` (utm_source=website, utm_medium=placement) for Play Console acquisition reports.

## Publish
Push to `main`; GitHub Pages rebuilds in about a minute. When the app changes what it collects or which permissions
it asks for, update `privacy/index.html` and its "Last updated" date. When the widget count changes, update
`content/widgets.json`, the numbers in `content/home.html` and the `llms.txt` facts in `tools/build.py`, then rebuild.
