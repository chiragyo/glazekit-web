#!/usr/bin/env python3
"""Build the GlazeKit website from content/ into plain static HTML (Python 3.9+, standard library only).

    python3 tools/build.py

Generates: index.html, widgets/, blog/ (hub, topic pages, 25 articles, feed.xml), 404.html, sitemap.xml,
robots.txt and llms.txt. privacy/ and terms/ are hand-written legal pages and are not touched.
The build stops with an error on an unknown article/widget link, a missing image or a duplicate keyword.

Content shortcodes (articles and content/home.html):
  [[w:RENDER|caption]]          one real widget render on a wallpaper panel (RENDER = file stem in assets/img/w)
  [[ws:R1,R2,R3|caption]]       several renders side by side on one wallpaper
  [[app:CAPTURE|caption]]       a real app capture in a phone frame (assets/img/app/CAPTURE.webp)
  [[a:slug|text]]               link to an article
  [[widget:id|text]]            link to a widget on /widgets/
  [[cta]]                       the article's app call-to-action box
  {{play:placement}}            Google Play URL with a referrer for Play Console attribution
  {{base}}                      site base path
"""
import datetime as dt
import html
import json
import pathlib
import re
import sys
from email.utils import format_datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"

# ---- Site config (change SITE/BASE here when moving to a custom domain, then rebuild) ----
SITE = "https://chiragyo.github.io/glazekit-web"
BASE = "/glazekit-web"
PLAY = "https://play.google.com/store/apps/details?id=com.glazekit.app"
NAME = "GlazeKit"
AUTHOR = "Chirag Prajapati"
PUBLISHER = "Mrityonjaya Games"  # "Offered by" on Google Play
EMAIL = "team.mrityonjayagames@gmail.com"
LEGAL_UPDATED = "2026-12-03"
SITE_UPDATED = "2026-12-07"

CATS = {
    "CLOCK": ("clock", "Clock & Date", "Digital, analog, word, orbit and display-font clocks, dates, alarms and timers."),
    "WORLD": ("world", "World & Sky", "World time, meeting planner, sun, moon, golden hour and prayer times, calculated on your phone."),
    "BATTERY": ("battery", "Battery & Device", "Battery rings, vials, history, forecast and health, storage and device stats."),
    "CALENDAR": ("calendar", "Calendar & Productivity", "Month, week and agenda views, countdowns, habits, focus, water and mood."),
    "PHOTO": ("photo", "Photo & Memories", "Frames, polaroids, collages, photo calendar, film strip, shapes and memories."),
    "TEXT": ("text", "Text & Notes", "Notes, checklists, quotes, word of the day, flashcards, doodles and journals."),
    "SHORTCUTS": ("shortcuts", "Shortcuts & Tools", "App folders, search, quick settings, torch, media, calculator and quick capture."),
    "FUN": ("fun", "Fun & Games", "Tic-tac-toe, spin wheel, decision dice and truth or dare, right on your home screen."),
}

CLUSTERS = {
    "home-screen-design": ("Home screen design", "Aesthetic, minimalist and dark Android setups: layouts, colour and glass widgets that stay readable."),
    "widget-guides": ("Widget guides & fixes", "Adding, resizing and fixing Android widgets on Pixel, Samsung, Xiaomi, vivo and other launchers."),
    "clocks-and-time": ("Clocks & time", "Clock, word clock, world clock and countdown widgets, and how to choose between them."),
    "sun-moon-sky": ("Sun, moon & sky", "Moon phases, golden hour, sunrise, sunset and prayer times, computed on your phone."),
    "everyday-widgets": ("Everyday widgets", "Habits, notes, photos and battery widgets that are useful at a glance."),
}

ERRORS = []


def fail(msg):
    ERRORS.append(msg)


def esc(s):
    return html.escape(s, quote=True)


def url(path):
    """Site-absolute path for a page path such as 'blog/x/'."""
    return f"{BASE}/{path}" if path else f"{BASE}/"


def abs_url(path):
    return f"{SITE}/{path}"


def play(placement):
    return f"{PLAY}&amp;referrer=utm_source%3Dwebsite%26utm_medium%3D{placement}"


# ---------------------------------------------------------------- data
SIZES = json.loads((ROOT / "assets/img/w/sizes.json").read_text())
WIDGETS = json.loads((CONTENT / "widgets.json").read_text())
WIDGET_IDS = {w["id"] for w in WIDGETS}
APP_SHOTS = {p.stem for p in (ROOT / "assets/img/app").glob("*.webp")}


def read_article(path):
    text = path.read_text()
    m = re.match(r"\s*<!--meta\s*(\{.*?\})\s*-->\s*", text, re.S)
    if not m:
        raise SystemExit(f"{path.name}: missing <!--meta {{...}} --> header")
    meta = json.loads(m.group(1))
    meta["slug"] = path.stem
    meta["body"] = text[m.end():]
    meta.setdefault("updated", meta["date"])
    return meta


ARTICLES = sorted((read_article(p) for p in (CONTENT / "articles").glob("*.html")), key=lambda a: a["order"])
BY_SLUG = {a["slug"]: a for a in ARTICLES}


# ---------------------------------------------------------------- shortcodes
def render_img(stem, cls="wimg", lazy=True, alt=None):
    if stem not in SIZES:
        fail(f"unknown render {stem}")
        return ""
    w, h = SIZES[stem]
    alt = esc(alt if alt is not None else alt_for(stem))
    load = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    return f'<img class="{cls}" src="{BASE}/assets/img/w/{stem}.webp" width="{w}" height="{h}" alt="{alt}"{load}>'


def alt_for(stem):
    kid = stem[2:]
    for w in WIDGETS:
        if w["id"] == kid:
            return f"{w['title']} widget from GlazeKit"
    if stem.startswith("p_glass_"):
        look = stem.split("_")[2].title()
        return f"Clock widget in the {look} glass look"
    if stem.startswith("c_display_"):
        return f"Display Clock widget, {stem[10:].replace('_', ' ')} design"
    return "GlazeKit widget"


def phone(stem, caption=""):
    if stem not in APP_SHOTS:
        fail(f"unknown app capture {stem}")
    small = f"{stem}-380" if f"{stem}-380" in APP_SHOTS else stem
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return (f'<figure class="phone-shot"><div class="frame"><img src="{BASE}/assets/img/app/{small}.webp" '
            f'width="380" height="799" alt="GlazeKit app screen: {esc(re.sub("<.*?>", "", caption) or stem)}" '
            f'loading="lazy" decoding="async"></div>{cap}</figure>')


def shortcodes(text, article=None):
    def w(m):
        stems, _, cap = m.group(2).partition("|")
        imgs = "".join(render_img(s.strip()) for s in stems.split(","))
        kind = "wall" if m.group(1) == "ws" else "wall single"
        cap = f"<figcaption>{cap}</figcaption>" if cap else ""
        return f'<figure class="{kind}"><div class="wall-in">{imgs}</div>{cap}</figure>'

    def a(m):
        slug, _, label = m.group(1).partition("|")
        if slug not in BY_SLUG:
            fail(f"link to unknown article {slug}")
        return f'<a href="{url("blog/" + slug + "/")}">{label or esc(BY_SLUG.get(slug, {}).get("title", slug))}</a>'

    def wl(m):
        wid, _, label = m.group(1).partition("|")
        if wid not in WIDGET_IDS:
            fail(f"link to unknown widget {wid}")
        return f'<a href="{url("widgets/")}#{wid}">{label}</a>'

    text = re.sub(r"\[\[(ws|w):([^\]]+)\]\]", w, text)
    text = re.sub(r"\[\[app:([^|\]]+)\|?([^\]]*)\]\]", lambda m: phone(m.group(1), m.group(2)), text)
    text = re.sub(r"\[\[a:([^\]]+)\]\]", a, text)
    text = re.sub(r"\[\[widget:([^\]]+)\]\]", wl, text)
    if article is not None:
        text = text.replace("[[cta]]", cta_box(article))
    text = re.sub(r"\{\{play:([a-z0-9_-]+)\}\}", lambda m: play(m.group(1)), text)
    return text.replace("{{base}}", BASE)


def play_icon():
    return ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M5 3.5v17a1 1 0 0 0 1.5.86l14-8.5'
            'a1 1 0 0 0 0-1.72l-14-8.5A1 1 0 0 0 5 3.5z"/></svg>')


def cta_box(art):
    c = art["cta"]
    imgs = "".join(render_img(s) for s in c["widgets"])
    return f"""<aside class="cta-box" aria-label="Get GlazeKit">
  <div class="cta-art"><div class="wall-in">{imgs}</div></div>
  <div class="cta-copy">
    <p class="eyebrow">Try it on your phone</p>
    <h2 class="cta-title">{c["title"]}</h2>
    <p>{c["text"]}</p>
    <a class="btn btn-primary" href="{play("article-" + art["slug"])}">{play_icon()}Get GlazeKit on Google Play</a>
    <p class="cta-note">One-time purchase · No ads · No subscription · Android 8.0+</p>
  </div>
</aside>"""


# ---------------------------------------------------------------- layout
NAV = [("widgets/", "Widgets"), ("#looks", "Glass looks"), ("blog/", "Guides"), ("#faq", "FAQ")]


def header(current):
    links = []
    for path, label in NAV:
        if path.startswith("#"):
            href = (url("") if current != "home" else "") + path
        else:
            href = url(path)
        cur = ' aria-current="page"' if current == path else ""
        links.append(f'<a class="nav-link" href="{href}"{cur}>{label}</a>')
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{url("")}"><img src="{BASE}/assets/icon.png" alt="" width="30" height="30">{NAME}</a>
    <nav class="site-nav" aria-label="Site">
      {"".join(links)}
      <a class="btn btn-primary btn-sm" href="{play("header")}">Get the app</a>
    </nav>
  </div>
</header>"""


def footer():
    cl = "".join(f'<li><a href="{url("blog/topics/" + k + "/")}">{v[0]}</a></li>' for k, v in CLUSTERS.items())
    cats = "".join(f'<li><a href="{url("widgets/")}#{v[0]}">{v[1]}</a></li>' for v in CATS.values())
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div class="foot-brand">
        <a class="brand" href="{url("")}"><img src="{BASE}/assets/icon.png" alt="" width="30" height="30" loading="lazy">{NAME}</a>
        <p>114 glass home screen widgets for Android. One-time purchase, no ads, no account.</p>
        <a class="btn btn-ghost btn-sm" href="{play("footer")}">{play_icon()}Google Play</a>
      </div>
      <nav aria-label="Widgets"><h2>Widgets</h2><ul>{cats}</ul></nav>
      <nav aria-label="Guides"><h2>Guides</h2><ul><li><a href="{url("blog/")}">All guides</a></li>{cl}</ul></nav>
      <nav aria-label="About"><h2>About</h2><ul>
        <li><a href="{url("")}#faq">FAQ</a></li>
        <li><a href="{url("privacy/")}">Privacy Policy</a></li>
        <li><a href="{url("terms/")}">Terms &amp; Conditions</a></li>
        <li><a href="mailto:{EMAIL}">Support</a></li>
        <li><a href="{url("blog/feed.xml")}">RSS feed</a></li>
      </ul></nav>
    </div>
    <p class="fine">© 2026 {AUTHOR}. Made in Ahmedabad, India. Google Play and Android are trademarks of Google LLC.</p>
  </div>
</footer>"""


def breadcrumbs(items):
    """items: list of (label, path or None)."""
    lis = []
    for i, (label, path) in enumerate(items):
        if path is None:
            lis.append(f'<li aria-current="page">{esc(label)}</li>')
        else:
            lis.append(f'<li><a href="{url(path)}">{esc(label)}</a></li>')
    schema = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": label, **({"item": abs_url(path)} if path is not None else {})}
            for i, (label, path) in enumerate(items)
        ],
    }
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{"".join(lis)}</ol></nav>', schema


def page(*, path, title, description, body, current="", schema=(), og_type="website", image="assets/og-image.jpg",
         noindex=False, extra_head="", body_class=""):
    canonical = abs_url(path)
    ld = "\n".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False, separators=(",", ":"))}</script>'
                   for s in schema)
    robots = '<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'
    if len(title) > 70:
        fail(f"{path}: title over 70 chars ({len(title)})")
    if not 70 <= len(description) <= 165:
        fail(f"{path}: description length {len(description)}")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">
{robots}
<meta name="theme-color" content="#060606">
<meta name="color-scheme" content="dark">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{abs_url(image)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="GlazeKit glass widgets on an Android home screen">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{BASE}/assets/icon.png" type="image/png">
<link rel="apple-touch-icon" href="{BASE}/assets/icon.png">
<link rel="alternate" type="application/rss+xml" title="GlazeKit guides" href="{abs_url("blog/feed.xml")}">
<link rel="preload" href="{BASE}/assets/fonts/bebas-neue-400.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="{BASE}/assets/site.css?v={SITE_UPDATED}">
<script>document.documentElement.classList.add('js')</script>
<script src="{BASE}/assets/site.js?v={SITE_UPDATED}" defer></script>
{extra_head}{ld}
</head>
<body{f' class="{body_class}"' if body_class else ""}>
{header(current)}
<main id="main">
{body}
</main>
{footer()}
</body>
</html>
"""


def write(path, content):
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content)


# ---------------------------------------------------------------- schema helpers
def org():
    return {"@type": "Organization", "name": PUBLISHER, "url": abs_url(""), "logo": abs_url("assets/icon-512.png"),
            "email": EMAIL}


def app_schema():
    return {
        "@context": "https://schema.org", "@type": "MobileApplication", "name": NAME,
        "alternateName": "GlazeKit: Glass Widgets, Clock", "operatingSystem": "Android 8.0 or later",
        "applicationCategory": "LifestyleApplication", "applicationSubCategory": "Personalization",
        "description": "A one-time-purchase studio of 114 glass home screen widgets for Android in 8 categories: clocks, "
                       "world and sky, battery, calendar and productivity, photos, notes, shortcuts and games. "
                       "No ads, no subscription, no account; every widget works offline.",
        "url": abs_url(""), "installUrl": PLAY, "downloadUrl": PLAY,
        "image": abs_url("assets/icon-512.png"), "screenshot": [abs_url(f"assets/img/play/0{i}-720.webp") for i in (1, 2, 3)],
        "softwareVersion": "1.0.0", "datePublished": "2026-12-06",
        "inLanguage": ["en", "es", "pt-BR", "de", "fr", "hi"],
        "offers": {"@type": "Offer", "price": "200.00", "priceCurrency": "INR", "url": PLAY,
                   "availability": "https://schema.org/InStock", "description": "One-time purchase on Google Play (price varies by country)"},
        "author": {"@type": "Person", "name": AUTHOR}, "publisher": org(),
    }


# ---------------------------------------------------------------- pages
def card(a, h="h3"):
    c = CLUSTERS[a["cluster"]][0]
    return f"""<article class="post-card" data-search="{esc((a['title'] + ' ' + a['description'] + ' ' + a['keyword'] + ' ' + c).lower())}" data-cluster="{a['cluster']}">
  <a href="{url('blog/' + a['slug'] + '/')}">
    <div class="post-art"><div class="wall-in">{render_img(a['hero'])}</div></div>
    <div class="post-body"><p class="post-meta">{esc(c)} · {read_time(a)} min read</p>
    <{h}>{esc(a['title'])}</{h}><p>{esc(a['description'])}</p></div>
  </a>
</article>"""


def read_time(a):
    words = len(re.sub(r"<[^>]+>|\[\[[^\]]*\]\]", " ", a["body"]).split())
    return max(3, round(words / 220))


def toc_and_ids(body):
    toc = []

    def add_id(m):
        attrs, inner = m.group(1), m.group(2)
        plain = re.sub(r"<[^>]+>", "", inner)
        hid = re.search(r'id="([^"]+)"', attrs)
        if hid:
            ident = hid.group(1)
        else:
            ident = re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")[:60]
            attrs += f' id="{ident}"'
        toc.append((ident, plain))
        return f"<h2{attrs}>{inner}</h2>"

    body = re.sub(r"<h2([^>]*)>(.*?)</h2>", add_id, body)
    return body, toc


def build_article(a):
    path = f"blog/{a['slug']}/"
    cname = CLUSTERS[a["cluster"]][0]
    crumbs, crumb_ld = breadcrumbs([("Home", ""), ("Guides", "blog/"), (cname, f"blog/topics/{a['cluster']}/"), (a["title"], None)])
    body, toc = toc_and_ids(shortcodes(a["body"], a))
    if "[[cta]]" not in a["body"]:
        fail(f"{a['slug']}: no [[cta]]")
    toc_html = "".join(f'<li><a href="#{i}">{esc(t)}</a></li>' for i, t in toc)
    faqs = a.get("faqs", [])
    faq_html = ""
    schema = [crumb_ld]
    if faqs:
        faq_html = '<section class="art-faq" aria-labelledby="faq-h"><h2 id="faq-h">Frequently asked questions</h2>' + "".join(
            f"<details><summary>{esc(q)}</summary><p>{shortcodes(ans)}</p></details>" for q, ans in faqs) + "</section>"
        schema.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>|\[\[[^|\]]*\||\]\]", "", ans)}}
            for q, ans in faqs]})
    schema.insert(0, {
        "@context": "https://schema.org", "@type": "BlogPosting", "headline": a["title"], "description": a["description"],
        "mainEntityOfPage": abs_url(path), "url": abs_url(path), "datePublished": a["date"], "dateModified": a["updated"],
        "image": [abs_url(f"assets/img/w/{a['hero']}.webp"), abs_url("assets/og-image.jpg")],
        "author": {"@type": "Person", "name": AUTHOR, "url": abs_url("")}, "publisher": org(),
        "keywords": a["keyword"], "articleSection": cname, "inLanguage": "en",
        "about": {"@type": "MobileApplication", "name": NAME, "operatingSystem": "Android", "url": abs_url("")},
    })
    rel = [BY_SLUG[s] for s in a.get("related", []) if s in BY_SLUG]
    for s in a.get("related", []):
        if s not in BY_SLUG:
            fail(f"{a['slug']}: related {s} unknown")
    for b in ARTICLES:
        if len(rel) >= 3:
            break
        if b["cluster"] == a["cluster"] and b is not a and b not in rel:
            rel.append(b)
    related = "".join(card(b) for b in rel[:3])
    upd = a["updated"]
    date_line = (f'<time datetime="{a["date"]}">{fmt_date(a["date"])}</time>' if upd == a["date"]
                 else f'Updated <time datetime="{upd}">{fmt_date(upd)}</time>')
    content = f"""<div class="wrap article-wrap">
{crumbs}
<article class="article">
  <header class="art-head">
    <p class="eyebrow"><a href="{url('blog/topics/' + a['cluster'] + '/')}">{esc(cname)}</a></p>
    <h1>{esc(a.get('h1', a['title']))}</h1>
    <p class="art-lead">{a['lead']}</p>
    <p class="art-meta">By {AUTHOR}, developer of GlazeKit · {date_line} · {read_time(a)} min read</p>
  </header>
  <figure class="wall art-hero"><div class="wall-in">{render_img(a['hero'], lazy=False)}</div></figure>
  <div class="answer" role="note"><p class="answer-h">Quick answer</p><p>{shortcodes(a['answer'])}</p></div>
  <div class="art-grid">
    <nav class="toc" aria-label="On this page"><p>On this page</p><ol>{toc_html}</ol></nav>
    <div class="prose">
{body}
{faq_html}
    </div>
  </div>
</article>
<section class="related" aria-labelledby="rel-h"><h2 id="rel-h" class="h3">Keep reading</h2><div class="post-grid">{related}</div></section>
</div>"""
    full_title = a["title"] + " | GlazeKit" if len(a["title"]) <= 54 else a["title"]
    write(path + "index.html", page(path=path, title=full_title, description=a["description"], body=content,
                                     current="blog/", schema=schema, og_type="article", body_class="is-article",
                                     extra_head=f'<meta property="article:published_time" content="{a["date"]}">\n'
                                                f'<meta property="article:modified_time" content="{upd}">\n'))


def fmt_date(d):
    return dt.date.fromisoformat(d).strftime("%-d %B %Y")


def build_blog():
    crumbs, crumb_ld = breadcrumbs([("Home", ""), ("Guides", None)])
    chips = '<button type="button" class="chip" data-filter="" aria-pressed="true">All</button>' + "".join(
        f'<button type="button" class="chip" data-filter="{k}" aria-pressed="false">{esc(v[0])}</button>' for k, v in CLUSTERS.items())
    sections = []
    for k, (name, desc) in CLUSTERS.items():
        posts = [a for a in ARTICLES if a["cluster"] == k]
        sections.append(f"""<section class="cluster" data-cluster-section="{k}" aria-labelledby="c-{k}">
  <div class="cluster-head"><h2 id="c-{k}" class="h3"><a href="{url('blog/topics/' + k + '/')}">{esc(name)}</a></h2><p>{esc(desc)}</p></div>
  <div class="post-grid">{''.join(card(a) for a in posts)}</div>
</section>""")
    body = f"""<div class="wrap">
{crumbs}
<header class="hub-head">
  <p class="eyebrow">GlazeKit guides</p>
  <h1 class="display">Android widget <span class="y">guides</span></h1>
  <p class="lead">Practical, tested guides to Android home screen widgets: how to add, resize and fix them, and how to
  build a calm, good-looking setup that is useful at a glance. {len(ARTICLES)} guides in {len(CLUSTERS)} topics.</p>
  <div class="search-row">
    <label class="search"><span class="sr-only">Search guides</span>
      <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-4-4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
      <input type="search" id="q" placeholder="Search guides, e.g. resize, moon, Samsung" autocomplete="off" data-search-input=".post-card">
    </label>
    <div class="chips" role="group" aria-label="Filter by topic">{chips}</div>
  </div>
  <p class="search-empty" hidden>No guide matches that search. Try a shorter word.</p>
</header>
{''.join(sections)}
</div>"""
    schema = [crumb_ld, {"@context": "https://schema.org", "@type": "CollectionPage", "name": "GlazeKit guides",
                         "url": abs_url("blog/"), "hasPart": [{"@type": "BlogPosting", "headline": a["title"],
                                                                 "url": abs_url(f"blog/{a['slug']}/")} for a in ARTICLES]}]
    write("blog/index.html", page(path="blog/", title="Android Widget Guides: Home Screen Setup, Fixes & Ideas | GlazeKit",
                                  description="Practical guides to Android home screen widgets: add, resize and fix widgets, plus aesthetic, minimalist and dark setup ideas.",
                                  body=body, current="blog/", schema=schema))
    for k, (name, desc) in CLUSTERS.items():
        path = f"blog/topics/{k}/"
        crumbs, crumb_ld = breadcrumbs([("Home", ""), ("Guides", "blog/"), (name, None)])
        posts = [a for a in ARTICLES if a["cluster"] == k]
        others = "".join(f'<a class="chip" href="{url("blog/topics/" + o + "/")}">{esc(v[0])}</a>' for o, v in CLUSTERS.items() if o != k)
        body = f"""<div class="wrap">
{crumbs}
<header class="hub-head"><p class="eyebrow">Topic</p><h1 class="display">{esc(name)}</h1><p class="lead">{esc(desc)}</p></header>
<div class="post-grid">{''.join(card(a, 'h2') for a in posts)}</div>
<nav class="other-topics" aria-label="Other topics"><p>More topics</p><div class="chips">{others}</div></nav>
</div>"""
        schema = [crumb_ld, {"@context": "https://schema.org", "@type": "CollectionPage", "name": name, "url": abs_url(path),
                             "hasPart": [{"@type": "BlogPosting", "headline": a["title"], "url": abs_url(f"blog/{a['slug']}/")} for a in posts]}]
        title = f"{name}: Android Widget Guides | GlazeKit"
        write(path + "index.html", page(path=path, title=title, description=f"{desc} {len(posts)} practical guides from the GlazeKit team.",
                                        body=body, current="blog/", schema=schema))


WIDGET_GUIDES = {
    "word_clock": "word-clock-widget-android", "world_clock": "world-clock-widget-android",
    "meeting_planner": "world-clock-widget-android", "moon_calendar": "moon-phase-widget-android",
    "sun_moon": "sunrise-sunset-widget-android", "daylight_trend": "sunrise-sunset-widget-android",
    "golden_hour": "golden-hour-widget", "prayer_times": "prayer-times-widget-android",
    "habit_tracker": "habit-tracker-widget-android", "habit_heatmap": "habit-tracker-widget-android",
    "event_countdown": "countdown-widget-android", "days_counter": "countdown-widget-android",
    "photo_countdown": "countdown-widget-android", "battery_ring": "battery-widget-android",
    "charge_target": "battery-widget-android", "battery_health": "battery-widget-android",
    "photo_frame": "photo-widget-android", "photo_calendar": "photo-widget-android",
    "quick_note": "notes-widget-android", "checklist": "notes-widget-android", "pinboard": "notes-widget-android",
    "digital_clock": "clock-widget-android", "analog_clock": "clock-widget-android", "display_clock": "clock-widget-android",
}


def build_widgets():
    crumbs, crumb_ld = breadcrumbs([("Home", ""), ("Widgets", None)])
    jump = "".join(f'<a class="chip" href="#{v[0]}">{esc(v[1])} <span>{sum(1 for w in WIDGETS if w["cat"] == k)}</span></a>'
                   for k, v in CATS.items())
    secs = []
    for k, (cid, cname, cdesc) in CATS.items():
        items = []
        for w in (w for w in WIDGETS if w["cat"] == k):
            stem = "k_" + w["id"]
            guide = WIDGET_GUIDES.get(w["id"])
            gl = f'<a class="wguide" href="{url("blog/" + guide + "/")}">Read the guide</a>' if guide else ""
            size = w["size"] if w["size"] == w["min"] else f"{w['min']} to {w['size']}"
            size_note = f"Default {w['size']}, min {w['min']}" if w["size"] != w["min"] else f"Size {w['size']}"
            items.append(f"""<li class="wcard" id="{w['id']}" data-search="{esc((w['title'] + ' ' + w['desc'] + ' ' + cname).lower())}">
  <div class="wall-in">{render_img(stem)}</div>
  <h3>{esc(w['title'])}</h3><p>{esc(w['desc'])}</p><p class="wsize">{size_note} cells</p>{gl}
</li>""")
        secs.append(f"""<section class="wcat" id="{cid}" aria-labelledby="h-{cid}">
  <div class="cluster-head"><h2 id="h-{cid}" class="h3">{esc(cname)} <span class="count">{len(items)}</span></h2><p>{esc(cdesc)}</p></div>
  <ul class="wgrid">{''.join(items)}</ul>
</section>""")
    body = f"""<div class="wrap">
{crumbs}
<header class="hub-head">
  <p class="eyebrow">The full catalogue</p>
  <h1 class="display">All 114 <span class="y">GlazeKit widgets</span></h1>
  <p class="lead">Every widget in the app, shown as a real render in the default Crystal glass look. Each one has several
  layouts and can be restyled on its own: glass look, colours, accent, fonts, corners and content.</p>
  <div class="search-row">
    <label class="search"><span class="sr-only">Search widgets</span>
      <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-4-4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
      <input type="search" placeholder="Search widgets, e.g. moon, habit, photo" autocomplete="off" data-search-input=".wcard">
    </label>
  </div>
  <nav class="chips jump" aria-label="Categories">{jump}</nav>
  <p class="search-empty" hidden>No widget matches that search.</p>
</header>
{''.join(secs)}
<section class="band-cta">
  <h2 class="display">Put them on <span class="y">your</span> home screen</h2>
  <p class="lead">All 114 widgets and every style in one purchase. No ads, no subscription, no account.</p>
  <a class="btn btn-primary" href="{play('widgets-page')}">{play_icon()}Get it on Google Play</a>
</section>
</div>"""
    schema = [crumb_ld, {"@context": "https://schema.org", "@type": "ItemList", "name": "GlazeKit widgets",
                         "numberOfItems": len(WIDGETS), "itemListElement": [
                             {"@type": "ListItem", "position": i + 1, "name": w["title"], "description": w["desc"],
                              "url": abs_url(f"widgets/#{w['id']}")} for i, w in enumerate(WIDGETS)]}]
    write("widgets/index.html", page(path="widgets/", title="All 114 Glass Widgets for Android: Full Catalogue | GlazeKit",
                                     description="See all 114 GlazeKit home screen widgets: clocks, world and sky, battery, calendar, photo, notes, shortcuts and games, as real renders.",
                                     body=body, current="widgets/", schema=schema))


def build_home():
    body = shortcodes((CONTENT / "home.html").read_text())
    # Above the fold: load hero renders eagerly; the main clock gets fetch priority.
    cut = body.index("<!-- ============ FACTS")
    hero = body[:cut].replace(' loading="lazy" decoding="async"', ' decoding="async"')
    hero = hero.replace('p_glass_crystal_tube.webp"', 'p_glass_crystal_tube.webp" fetchpriority="high"', 1)
    body = hero + body[cut:]
    feat = [BY_SLUG[s] for s in ["glass-widgets-android", "how-to-add-widgets-android", "aesthetic-android-home-screen",
                                 "golden-hour-widget", "habit-tracker-widget-android", "do-widgets-drain-battery"]]
    body = body.replace("<!--GUIDES-->", "".join(card(a) for a in feat))
    faqs = re.findall(r"<details>\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>\s*</details>", body, re.S)
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": html.unescape(q), "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub(r"<[^>]+>", "", a))}}
        for q, a in faqs]}
    site_ld = {"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": abs_url(""), "publisher": org()}
    write("index.html", page(path="", title="GlazeKit: 114 Glass Home Screen Widgets for Android",
                             description="114 premium glass widgets for your Android home screen: clocks, calendars, battery, photos, notes and tools. Pay once. No ads, no account.",
                             body=body, current="home", schema=[app_schema(), site_ld, faq_ld]))


def build_404():
    body = f"""<section class="final"><div class="wrap">
<img class="app-icon" src="{BASE}/assets/icon.png" alt="" width="88" height="88">
<h1 class="display">This page <span class="y">slipped off the glass</span></h1>
<p class="lead">The link may be old or mistyped. These might help:</p>
<div class="hero-ctas center-row"><a class="btn btn-primary" href="{url('')}">GlazeKit home</a>
<a class="btn btn-ghost" href="{url('widgets/')}">All widgets</a><a class="btn btn-ghost" href="{url('blog/')}">Guides</a></div>
</div></section>"""
    write("404.html", page(path="404.html", title="Page not found | GlazeKit",
                           description="This page could not be found. Browse the GlazeKit widget catalogue or the Android widget guides instead.",
                           body=body, noindex=True))


def build_seo_files():
    entries = [("", SITE_UPDATED, "1.0"), ("widgets/", SITE_UPDATED, "0.9"), ("blog/", SITE_UPDATED, "0.8")]
    entries += [(f"blog/topics/{k}/", SITE_UPDATED, "0.6") for k in CLUSTERS]
    entries += [(f"blog/{a['slug']}/", a["updated"], "0.7") for a in ARTICLES]
    entries += [("privacy/", LEGAL_UPDATED, "0.3"), ("terms/", LEGAL_UPDATED, "0.3")]
    xml = "".join(f"  <url><loc>{abs_url(p)}</loc><lastmod>{d}</lastmod><priority>{pr}</priority></url>\n" for p, d, pr in entries)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{xml}</urlset>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {abs_url('sitemap.xml')}\n")
    items = "".join(f"""<item><title>{esc(a['title'])}</title><link>{abs_url('blog/' + a['slug'] + '/')}</link>
<guid isPermaLink="true">{abs_url('blog/' + a['slug'] + '/')}</guid>
<pubDate>{format_datetime(dt.datetime.fromisoformat(a['date'] + 'T09:00:00+05:30'))}</pubDate>
<category>{esc(CLUSTERS[a['cluster']][0])}</category><description>{esc(a['description'])}</description></item>
""" for a in sorted(ARTICLES, key=lambda a: a["date"], reverse=True))
    write("blog/feed.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>
<title>GlazeKit guides</title><link>{abs_url('blog/')}</link>
<atom:link href="{abs_url('blog/feed.xml')}" rel="self" type="application/rss+xml"/>
<description>Android home screen and widget guides from the makers of GlazeKit.</description><language>en</language>
{items}</channel></rss>
""")
    guides = "\n".join(f"- [{a['title']}]({abs_url('blog/' + a['slug'] + '/')}): {a['description']}" for a in ARTICLES)
    cats = "\n".join(f"- {v[1]} ({sum(1 for w in WIDGETS if w['cat'] == k)}): {v[2]}" for k, v in CATS.items())
    write("llms.txt", f"""# GlazeKit

> GlazeKit is a paid Android app (one-time purchase on Google Play, package com.glazekit.app) with 114 glass-style home
> screen widgets in 8 categories. Each placed widget can be styled on its own. No ads, no subscription, no in-app
> purchases, no account; every widget works offline. Android 8.0 or later. English, Spanish, Portuguese, German, French, Hindi.

Facts:
- Widget styles: 7 built-in glass looks (Crystal, Emerald, Ocean, Smoke, Amethyst, Amber, Clear) plus clear, minimal, gradient, paper and Material You styles; adjustable opacity, colours, accent, fonts, corners and layout.
- Android widgets cannot blur the wallpaper behind them; GlazeKit's glass is a crafted tint, highlight and rim.
- Sun, moon, golden hour and prayer times are calculated on the phone from a city chosen from a bundled offline list; no GPS needed.
- Clocks tick using Android's own clock views; no widget uses the internet. Optional anonymous usage and crash reports can be turned off in Settings.
- Publisher on Google Play: {PUBLISHER}. Developer: {AUTHOR}, Ahmedabad, India. Support: {EMAIL}.

Widget categories:
{cats}

## Key pages
- [Home]({abs_url('')}): what GlazeKit is, glass looks, FAQ
- [All 114 widgets]({abs_url('widgets/')}): the full catalogue with real renders
- [Google Play listing]({PLAY})
- [Privacy Policy]({abs_url('privacy/')})

## Guides
{guides}
""")


def check_links():
    """Every internal href/src in generated pages must resolve to a file."""
    for f in ROOT.rglob("*.html"):
        if any(p in f.parts for p in ("content", "tools", ".git")):
            continue
        text = f.read_text()
        for ref in re.findall(r'(?:href|src)="(/glazekit-web/[^"#?]*)', text):
            rel = ref[len(BASE) + 1:]
            target = ROOT / rel
            if rel == "" or rel.endswith("/"):
                target = target / "index.html"
            if not target.exists():
                fail(f"{f.relative_to(ROOT)}: broken link {ref}")
        for frag in re.findall(r'href="#([^"]+)"', text):
            if f'id="{frag}"' not in text:
                fail(f"{f.relative_to(ROOT)}: missing anchor #{frag}")


def main():
    kws = [a["keyword"] for a in ARTICLES]
    if len(set(kws)) != len(kws):
        fail("duplicate primary keyword")
    for a in ARTICLES:
        for k in ("title", "description", "keyword", "cluster", "date", "hero", "answer", "lead", "cta", "order"):
            if k not in a:
                fail(f"{a['slug']}: missing {k}")
        build_article(a)
    build_blog()
    build_widgets()
    build_home()
    build_404()
    build_seo_files()
    check_links()
    if ERRORS:
        print("\n".join("ERROR " + e for e in ERRORS))
        sys.exit(1)
    print(f"built: home, widgets ({len(WIDGETS)}), blog hub, {len(CLUSTERS)} topics, {len(ARTICLES)} articles")


if __name__ == "__main__":
    main()
