# GlazeKit website — audit, research and SEO strategy

Written 2026-12-07. Owner: Chirag Prajapati. Site: https://chiragyo.github.io/glazekit-web/ (GitHub Pages, static).
App: https://play.google.com/store/apps/details?id=com.glazekit.app

## 1. Audit (before this rebuild)

**Website (2026-12-04 version):** one landing page, privacy, terms, 404. Fast (no framework, no trackers) and well
structured, but:
- Claims were out of date: "100+ widgets, 7 categories". The app ships **114 widgets in 8 categories** (Fun & Games was
  added in P12) — the Play listing already says 114.
- No real visuals: the screenshot section was five "Screenshot coming soon" placeholders and the hero was a CSS mock.
- `og:image` was the app icon (no 1200×630 share image), `twitter:card` was `summary`.
- One indexable page with content, so nothing could rank for anything but the brand name. No blog, no widget pages,
  no internal links, no breadcrumbs, a 3-URL sitemap.
- Mint accent; the Play listing graphics use the dark bento look with a yellow accent (#FFCE0A) and Bebas Neue, so the
  site and store page did not look like the same product.

**Play listing (read 2026-12-07):** title "GlazeKit: Glass Widgets, Clock", offered by Mrityonjaya Games, ₹200 (India),
v1.0.0 released 6 Dec 2026, 0+ downloads, no ratings yet, Android 8.0+, Family Library eligible, 22 screenshots.
Data safety: no data shared; may collect location, app activity, app info & performance (Firebase, opt-out in Settings).
→ The site must not show ratings, review quotes or download numbers: there are none yet.

## 2. Competitor landscape

| App (Play) | Positioning seen in listings/aggregators | Web presence |
|---|---|---|
| Glass Widgets (AppsLab Co., `com.appslab.glass.widgets`) | 350+ glass widgets, free with ads/IAP, Android 12+, 100k+ installs | Ranks via Play + APK mirrors; little own content |
| Glass Widgets & Theme Pro (`com.glasswidgets`) | New (Mar 2026), widgets + wallpapers | Aggregator pages only |
| DarkGlass Widgets, Glass Widget: AOD, GlassX, Glassify | Glassmorphism packs, wallpapers, AOD | Aggregator pages; Glassify is iOS |
| KWGT + glass packs | DIY widget maker; packs need KWGT Pro | Strong docs/community; tutorials rank |
| Single-purpose apps (MoonPane, Sunfaro, word-clock apps) | One widget type each | Thin web pages; SERPs dominated by App Store listings |

What the SERPs show (manual checks, US results, Dec 2026):
- **Broad "aesthetic / customize home screen" queries** are owned by large publishers (Tom's Guide, Android Authority,
  TechRadar). Hard to rank short-term; worth one strong, practical guide each for topical authority.
- **"How to add / resize widgets", Samsung-specific, "widgets not updating"** are answered by OEM support pages and
  how-to sites. Medium difficulty; an up-to-date, launcher-by-launcher answer is a realistic opportunity.
- **Widget-type long tails** ("word clock widget android", "moon phase widget android offline", "golden hour widget",
  "prayer times widget offline", "habit tracker widget android") return mostly App Store/Play listings and forum posts —
  few genuinely helpful web articles. **This is the best realistic opportunity**, and it maps 1:1 to real GlazeKit widgets.
- Glass-widget competitors lead with a widget count and dense dark walls; almost none explain *how* glass widgets work
  on Android (no real blur) or how to keep them readable. GlazeKit can own that explanation honestly.

No paid keyword tool was used, so there are no search-volume or difficulty numbers here. Difficulty below is a
qualitative estimate from who ranks today. Validate with Search Console data after 6–8 weeks.

## 3. Keyword map (one primary keyword per URL)

| URL | Primary keyword | Intent | Difficulty (est.) |
|---|---|---|---|
| `/` | glass widgets android / glass home screen widgets | commercial / navigational | medium |
| `/widgets/` | android home screen widgets list, glass clock widget, (114 long tails by name) | commercial | low–medium |
| `/blog/` | android widget guides | informational hub | — |

Articles (25, five clusters):

| # | Cluster | Slug | Primary keyword | Intent | Est. |
|---|---|---|---|---|---|
| 1 | Home screen design | aesthetic-android-home-screen | aesthetic android home screen | how-to | high |
| 2 | Home screen design | glass-widgets-android | glass widgets android | commercial-info | medium |
| 3 | Home screen design | transparent-widgets-android | transparent widgets android | how-to | medium |
| 4 | Home screen design | minimalist-android-home-screen | minimalist android home screen | how-to | medium |
| 5 | Home screen design | dark-android-home-screen | dark android home screen ideas | inspiration | medium |
| 6 | Home screen design | match-widgets-to-wallpaper | match widgets to wallpaper | how-to | low |
| 7 | Home screen design | android-home-screen-layout-ideas | android home screen layout ideas | inspiration | medium |
| 8 | Widget guides | how-to-add-widgets-android | how to add widgets on android | how-to | medium |
| 9 | Widget guides | how-to-resize-widgets-android | how to resize widgets on android | how-to | medium |
| 10 | Widget guides | samsung-widget-customization | customize widgets samsung | how-to | medium |
| 11 | Widget guides | android-widgets-not-updating | android widgets not updating | troubleshooting | medium |
| 12 | Widget guides | do-widgets-drain-battery | do widgets drain battery android | question | low |
| 13 | Widget guides | kwgt-alternative | kwgt alternative | comparison | low–medium |
| 14 | Clocks & time | clock-widget-android | clock widget android (styles) | commercial-info | medium |
| 15 | Clocks & time | word-clock-widget-android | word clock widget android | commercial-info | low |
| 16 | Clocks & time | world-clock-widget-android | world clock widget android / time zone widget | commercial-info | low–medium |
| 17 | Clocks & time | countdown-widget-android | countdown widget android | commercial-info | low–medium |
| 18 | Sun, moon & sky | moon-phase-widget-android | moon phase widget android | commercial-info | low |
| 19 | Sun, moon & sky | golden-hour-widget | golden hour widget / when is golden hour | info + tool | low–medium |
| 20 | Sun, moon & sky | prayer-times-widget-android | prayer times widget android offline | commercial-info | medium |
| 21 | Sun, moon & sky | sunrise-sunset-widget-android | sunrise sunset widget android | commercial-info | low |
| 22 | Everyday widgets | habit-tracker-widget-android | habit tracker widget android | commercial-info | medium |
| 23 | Everyday widgets | battery-widget-android | battery widget android (charge to 80%) | commercial-info | medium |
| 24 | Everyday widgets | photo-widget-android | photo widget android | commercial-info | medium |
| 25 | Everyday widgets | notes-widget-android | notes widget android (sticky notes, checklist) | commercial-info | medium |

Rules each article follows: one primary keyword in title, H1, first paragraph, URL and meta description; a 2–3 sentence
"Quick answer" block at the top (feature-snippet and AI-answer friendly); question-style H2s where natural; real
GlazeKit renders as illustrations (never mock-ups); facts checked against the app's code (e.g. golden hour = sun between
−4° and +6°; prayer methods MWL 18/17, ISNA 15/15, Egyptian 19.5/17.5, Karachi 18/18, Umm al-Qura 18.5 + 90 min);
honest limits (no real backdrop blur, launcher differences); 3–5 internal links; one contextual app CTA; 3–5 FAQs.

## 4. GEO (AI-answer) and snippet tactics
- Short, self-contained definitions and numbered steps near the top of each page; tables for comparisons.
- Consistent entity facts across pages and `llms.txt`: GlazeKit = paid Android app, 114 widgets, 8 categories, 7 glass
  looks, Android 8.0+, offline widgets, no ads/subscription/account, 6 languages.
- Structured data: `MobileApplication` + `WebSite` (home), `ItemList` (widgets), `Article`/`BlogPosting` + `BreadcrumbList`
  (+ `FAQPage` where a page has FAQs) on articles, `CollectionPage` on hubs. Note: Google shows FAQ rich results only for
  authoritative government/health sites since 2023, so FAQ markup is for machine readability, not a SERP feature.
- `llms.txt` at the site root summarises the product and links to the key pages.

## 5. Technical SEO (implemented)
Canonical URL on every page, unique titles/descriptions, Open Graph + Twitter large image (real feature graphic),
breadcrumbs (visible + schema), XML sitemap with lastmod, robots.txt, RSS feed for the blog, clean `/folder/` URLs,
`lang`, `theme-color`, lazy images with width/height (no layout shift), WebP, no render-blocking third parties, a 404
with `noindex`. All pages are generated from `content/` by `tools/build.py`, so header, footer, schema and links stay
consistent; the build fails on a broken internal link.

## 6. Measurement and next steps (owner actions)
1. Verify the site in **Google Search Console** (HTML-tag method works on GitHub Pages) and submit `sitemap.xml`.
   Also Bing Webmaster Tools (it feeds several AI assistants).
2. Link the site from the Play listing (store "Website" field) and the developer page; link back from the app's Help.
3. Consider a custom domain (e.g. glazekit.app) before links accumulate: change `SITE`/`BASE` in `tools/build.py`,
   add a `CNAME` file, rebuild; GitHub Pages redirects the old path.
4. After reviews exist on Play, add `aggregateRating` to the app schema (never before, never invented).
5. Every 4–6 weeks: read Search Console queries, refresh articles that rank 8–20, add an article where impressions
   show demand (candidates: Material You widgets, lock-screen vs home-screen widgets, Xiaomi/HyperOS widget guide,
   flashcards widget, water reminder widget, mood tracker widget).
6. Localise the landing page into es / pt-BR / de / fr / hi (the app already ships these languages) with `hreflang`.

No ranking or AI-recommendation outcome is promised: these changes make the site eligible and useful; results depend
on competition, links and time.
