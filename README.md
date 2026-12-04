# glazekit-web

Marketing website for **GlazeKit**, the glass home-screen widget studio for Android.
Static site on GitHub Pages: no build step, no framework, no trackers, no third-party requests.

| Page | Path |
|---|---|
| Home (landing) | `/` |
| Privacy Policy (Play Console URL) | `/privacy/` |
| Terms & Conditions | `/terms/` |
| Not found | `404.html` |

## Files
- `assets/site.css` — the one stylesheet for every page
- `assets/site.js` — live clock, calendar, Studio demo, scroll reveals (≈5 KB, no libraries)
- `assets/fonts/` — Outfit 300/500 from the app (SIL OFL, licence beside it)
- `assets/screens/` — put app screenshots here
- `robots.txt`, `sitemap.xml` — search engines

## Placeholders to replace
1. **Screenshots** (`index.html`, section `#screens`): export 1080×2340 WebP files to `assets/screens/`
   and replace each `<div class="ph">…</div>` with
   `<img src="assets/screens/NAME.webp" alt="…" width="1080" height="2340" loading="lazy" decoding="async">`.
2. **Share image**: design a 1200×630 `assets/og-image.png`, point `og:image` at it and change
   `twitter:card` to `summary_large_image`.

## Speed rules (keep them when editing)
No backdrop blur, no video, no web-font beyond the two Outfit weights, images lazy-loaded with
width/height, animations on transform/opacity only, `prefers-reduced-motion` respected.

## Publish
Push to `main`; GitHub Pages rebuilds in about a minute.
When the app changes what it collects or which permissions it asks for, update `privacy/index.html`
and its "Last updated" date.
